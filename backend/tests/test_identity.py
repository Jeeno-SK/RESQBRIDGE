import json
from pathlib import Path
from unittest.mock import patch
from uuid import uuid4

import pytest
from django.contrib.sessions.models import Session
from django.db import IntegrityError, transaction
from django.test import Client
from django.urls import resolve

from apps.identity.models import Membership, Organization, PlatformGrant, User
from common.outbox.models import OutboxEvent

AUTH = "/api/v1/auth/session/"
CSRF = "/api/v1/auth/csrf/"
ORGS = "/api/v1/organizations/"
MEMBERS = "/api/v1/memberships/"
PASSWORD = "fixture-password"
pytestmark = pytest.mark.django_db


def write(client, method, path, body=None, **headers):
    csrf = client.get(CSRF).json()["csrf_token"]
    return client.generic(
        method,
        path,
        json.dumps(body) if body is not None else "",
        content_type="application/json",
        headers={"X-CSRFToken": csrf, **headers},
    )


def login(client, user, password=PASSWORD):
    return write(client, "POST", AUTH, {"login": user.login, "password": password})


def account(user):
    return f"/api/v1/accounts/{user.pk}/"


@pytest.fixture
def identity():
    admin = User.objects.create_user("admin", PASSWORD)
    member = User.objects.create_user("member", PASSWORD)
    operator = User.objects.create_user("operator", PASSWORD)
    org = Organization.objects.create(code="sample", display_name="Sample")
    Membership.objects.create(org=org, user=admin, state="active", role="admin")
    membership = Membership.objects.create(
        org=org, user=member, state="active", role="reporter"
    )
    return admin, member, operator, org, membership


def test_m01_001_auth_and_logout(identity):
    admin, *_ = identity
    client = Client(enforce_csrf_checks=True)
    assert login(client, admin, "incorrect").status_code == 401
    assert client.get(AUTH).status_code == 401
    response = login(client, admin)
    assert response.status_code == 200
    cookie = response.cookies["sessionid"]
    assert cookie["secure"] and cookie["httponly"] and cookie["samesite"] == "Lax"
    key = cookie.value
    assert client.get(AUTH).json()["user_id"] == str(admin.pk)
    assert write(client, "DELETE", AUTH).status_code == 204
    assert not Session.objects.filter(pk=key).exists()
    client.cookies["sessionid"] = key
    assert client.get(AUTH).status_code == 401


@pytest.mark.parametrize(("age", "idle"), [(1800, 1800), (28800, 1)])
def test_m01_002_server_expiry(identity, age, idle):
    admin, *_ = identity
    client = Client(enforce_csrf_checks=True)
    assert login(client, admin).status_code == 200
    session = client.session
    session["issued"] -= age
    session["seen"] -= idle
    session.save()
    response = client.get(ORGS)
    assert response.status_code == 401
    assert "items" not in response.json()


def test_m01_003_scopes_and_atomic_bootstrap(identity):
    admin, _, operator, org, _ = identity
    client = Client(enforce_csrf_checks=True)
    assert login(client, admin).status_code == 200
    payload = {"code": "new", "display_name": "New"}
    assert write(client, "POST", ORGS, payload).status_code == 403
    PlatformGrant.objects.create(user=admin, provisioned_by=operator)
    with patch("apps.identity.services.emit", side_effect=IntegrityError):
        assert write(client, "POST", ORGS, payload).status_code == 409
    assert not Organization.objects.filter(code="new").exists()
    assert Membership.objects.count() == 2
    created = write(client, "POST", ORGS, payload)
    assert created.status_code == 201
    new_id = created.json()["id"]
    assert Membership.objects.filter(
        org_id=new_id, user=admin, role="admin", state="active"
    ).exists()
    assert (
        OutboxEvent.objects.filter(
            event_type="MembershipChanged", scope_org=new_id
        ).count()
        == 1
    )
    assert client.get(MEMBERS).status_code == 403
    assert (
        len(
            client.get(MEMBERS, headers={"X-Organization-ID": str(org.pk)}).json()[
                "items"
            ]
        )
        == 2
    )
    assert (
        len(client.get(MEMBERS, headers={"X-Organization-ID": new_id}).json()["items"])
        == 1
    )
    ids = {item["id"] for item in client.get(ORGS).json()["items"]}
    assert ids == {new_id, str(org.pk)}
    first = client.get(ORGS, {"limit": 1}).json()
    second = client.get(ORGS, {"cursor": first["next_cursor"], "limit": 1}).json()
    assert {first["items"][0]["id"], second["items"][0]["id"]} == ids


def test_m01_004_scope_and_escalation(identity):
    admin, member, operator, _, _ = identity
    client = Client(enforce_csrf_checks=True)
    login(client, admin)
    org = Organization.objects.create(code="other", display_name="Other")
    other = Membership.objects.create(
        org=org, user=operator, role="admin", state="active"
    )
    patch_body = {"state": "suspended"}
    assert (
        write(
            client, "PATCH", MEMBERS + f"{other.pk}/", patch_body, **{"If-Match": '"1"'}
        ).status_code
        == 404
    )
    assert (
        write(
            client, "POST", MEMBERS, {"user_id": str(operator.pk), "role": "reporter"}
        ).status_code
        == 404
    )
    assert (
        write(
            client, "POST", MEMBERS, {"user_id": str(admin.pk), "role": "auditor"}
        ).status_code
        == 403
    )
    valid = write(
        client, "POST", MEMBERS, {"user_id": str(member.pk), "role": "auditor"}
    )
    assert valid.status_code == 201 and valid.json()["state"] == "pending"
    assert (
        client.get(MEMBERS, headers={"X-Organization-ID": str(org.pk)}).status_code
        == 403
    )
    other.refresh_from_db()
    assert other.state == "active"
    member_client = Client(enforce_csrf_checks=True)
    login(member_client, member)
    assert member_client.get(MEMBERS).status_code == 403


def test_m01_005_activation_revokes_sessions(identity):
    admin, member, _, _, _ = identity
    client = Client(enforce_csrf_checks=True)
    victim = Client(enforce_csrf_checks=True)
    login(client, admin)
    login(victim, member)
    body = {"is_active": False}
    assert write(client, "PATCH", account(member), body).status_code == 428
    assert (
        write(client, "PATCH", account(member), body, **{"If-Match": '"2"'}).status_code
        == 412
    )
    assert (
        write(client, "PATCH", account(member), body, **{"If-Match": '"1"'}).status_code
        == 200
    )
    assert (
        OutboxEvent.objects.filter(
            event_type="AccountDeactivated", aggregate_id=member.pk
        ).count()
        == 1
    )
    assert (
        write(
            client, "PATCH", account(member), {"is_active": True}, **{"If-Match": '"2"'}
        ).status_code
        == 200
    )
    assert victim.get(AUTH).status_code == 401
    assert login(victim, member).status_code == 200


def test_m01_005_shared_and_last_admin(identity):
    admin, member, _, org, membership = identity
    client = Client(enforce_csrf_checks=True)
    login(client, admin)
    other = Organization.objects.create(code="other", display_name="Other")
    Membership.objects.create(org=other, user=member, role="reporter", state="active")
    version = {"If-Match": '"1"'}
    assert (
        write(
            client, "PATCH", account(member), {"is_active": False}, **version
        ).status_code
        == 403
    )
    assert (
        write(
            client,
            "PATCH",
            MEMBERS + f"{membership.pk}/",
            {"state": "suspended"},
            **version,
        ).status_code
        == 200
    )
    assert (
        write(
            client, "PATCH", account(admin), {"is_active": False}, **version
        ).status_code
        == 409
    )
    admin_row = Membership.objects.get(org=org, user=admin)
    assert (
        write(
            client,
            "PATCH",
            MEMBERS + f"{admin_row.pk}/",
            {"state": "revoked"},
            **version,
        ).status_code
        == 409
    )
    admin.refresh_from_db()
    assert admin.is_active


def test_m01_006_csrf_and_validation(identity):
    admin, *_ = identity
    client = Client(enforce_csrf_checks=True)
    assert client.post(AUTH, {"login": admin.login}).status_code == 403
    assert login(client, admin).status_code == 200
    assert client.post(ORGS, {"code": "denied"}).status_code == 403
    assert client.delete(AUTH).status_code == 403
    assert client.get(AUTH).status_code == 200
    assert (
        write(
            client, "POST", MEMBERS, {"role": [], "user_id": str(uuid4())}
        ).status_code
        == 422
    )
    assert Organization.objects.count() == 1


def test_identity_constraints(identity):
    admin, _, _, org, _ = identity
    for model, changes in [
        (User, {"login": " ", "password": "!"}),
        (Organization, {"code": "sample", "display_name": "Duplicate"}),
        (Membership, {"org": org, "user": admin, "role": "unknown"}),
        (PlatformGrant, {"user": admin, "provisioned_by": admin}),
    ]:
        with pytest.raises(IntegrityError), transaction.atomic():
            model.objects.create(**changes)


def test_contract_routes():
    path = Path(__file__).resolve().parents[2] / "contracts/openapi.yaml"
    contract = json.loads(path.read_text(encoding="utf-8"))
    ids = set()
    for route, operations in contract["paths"].items():
        for operation in operations.values():
            operation_id = operation["operationId"]
            if 3 <= int(operation_id[4:]) <= 12:
                ids.add(operation_id)
                assert (
                    resolve(route.replace("{id}", str(uuid4()))).func.__module__
                    == "apps.identity.views"
                )
    assert len(ids) == 10


def test_identity_success_response_contracts(identity):
    admin, member, operator, org, _ = identity
    PlatformGrant.objects.create(user=admin, provisioned_by=operator)
    client = Client(enforce_csrf_checks=True)
    csrf = client.get(CSRF)
    signed_in = login(client, admin)
    session = client.get(AUTH)
    organizations = client.get(ORGS)
    organization = write(
        client, "POST", ORGS, {"code": "extra", "display_name": "Extra"}
    )
    headers = {"X-Organization-ID": str(org.pk)}
    memberships = client.get(MEMBERS, headers=headers)
    created = write(
        client,
        "POST",
        MEMBERS,
        {"user_id": str(member.pk), "role": "auditor"},
        **headers,
    )
    updated = write(
        client,
        "PATCH",
        MEMBERS + created.json()["id"] + "/",
        {"state": "active"},
        **headers,
        **{"If-Match": created["ETag"]},
    )
    account_update = write(
        client,
        "PATCH",
        account(member),
        {"is_active": False},
        **headers,
        **{"If-Match": f'"{updated.json()["account_version"]}"'},
    )
    logout = write(client, "DELETE", AUTH)
    path = Path(__file__).resolve().parents[2] / "contracts/openapi.yaml"
    contract = json.loads(path.read_text(encoding="utf-8"))
    for number, response, status in [
        (3, csrf, 200),
        (4, signed_in, 200),
        (5, session, 200),
        (6, logout, 204),
        (7, organizations, 200),
        (8, organization, 201),
        (9, memberships, 200),
        (10, created, 201),
        (11, updated, 200),
        (12, account_update, 200),
    ]:
        assert response.status_code == status, response.content
        if status == 204:
            assert not response.content
            continue
        schema = contract["components"]["schemas"][f"API-{number:03d}Result"]
        keys = response.json().keys()
        assert set(schema["required"]) <= keys <= schema["properties"].keys()


def test_intake_selector_is_fail_closed():
    from apps.identity.selectors import intake_organization

    assert intake_organization() is None
    first = Organization.objects.create(code="first", display_name="First", intake=True)
    assert intake_organization() == first
    Organization.objects.create(code="second", display_name="Second", intake=True)
    assert intake_organization() is None
