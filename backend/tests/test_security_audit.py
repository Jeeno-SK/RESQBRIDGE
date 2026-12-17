import json
import logging
from pathlib import Path
from unittest.mock import patch
from uuid import uuid4

import pytest
from django.core.exceptions import ImproperlyConfigured
from django.db import DatabaseError, transaction
from django.test import Client, RequestFactory

from apps.identity.models import Membership, Organization, PlatformGrant, User
from apps.security_audit.models import AuditEvent, RateCounter, SecurityEvent
from apps.security_audit.policy import load_allowed_hosts, load_policy, trusted_source
from common.audit import AuditUnavailable, record_audit
from common.outbox.models import OutboxEvent

from .test_identity import AUTH, MEMBERS, ORGS, PASSWORD, login, write

AUDIT = "/api/v1/audit-events/"
SECURITY = "/api/v1/security-events/"
pytestmark = pytest.mark.django_db


@pytest.fixture
def tenant():
    org = Organization.objects.create(code="audit-tenant", display_name="Audit tenant")
    admin = User.objects.create_user("audit-admin", PASSWORD)
    auditor = User.objects.create_user("audit-reader", PASSWORD)
    Membership.objects.create(org=org, user=admin, role="admin", state="active")
    Membership.objects.create(org=org, user=auditor, role="auditor", state="active")
    return org, admin, auditor


def test_tc_001_006_denial_and_redaction(tenant, caplog):
    org, admin, auditor = tenant
    client = Client(enforce_csrf_checks=True)
    reader = Client(enforce_csrf_checks=True)
    login(client, admin)
    login(reader, auditor)
    marker = "synthetic-private-input-5519"
    request_logger = logging.getLogger("resqbridge.http")
    request_logger.addHandler(caplog.handler)
    try:
        denial = write(
            client,
            "POST",
            MEMBERS,
            {"user_id": str(uuid4()), "role": "reporter"},
            **{"X-Organization-ID": str(org.pk)},
        )
        invalid = write(client, "POST", MEMBERS, {"password": marker})
    finally:
        request_logger.removeHandler(caplog.handler)
    assert denial.status_code == 404
    assert invalid.status_code == 422
    response = reader.get(SECURITY)
    assert response.status_code == 200
    rows = {row["correlation_id"]: row["outcome"] for row in response.json()["items"]}
    assert rows == {
        denial["X-Request-ID"]: "not_found",
        invalid["X-Request-ID"]: "validation_denied",
    }
    assert f"request_id={invalid['X-Request-ID']}" in caplog.text
    assert marker not in response.content.decode() + caplog.text
    assert list(SecurityEvent.objects.values_list("metadata", flat=True)) == [{}, {}]


def test_tc_002_003_business_event_correlation_and_immutability(tenant):
    org, admin, auditor = tenant
    actor = Client(enforce_csrf_checks=True)
    reader = Client(enforce_csrf_checks=True)
    login(actor, admin)
    login(reader, auditor)
    request = write(
        actor, "POST", MEMBERS, {"user_id": str(auditor.pk), "role": "reporter"}
    )
    assert request.status_code == 201
    first = AuditEvent.objects.get()
    assert first.org_id == org.pk and first.actor_id == admin.pk
    response = reader.get(AUDIT)
    assert response.status_code == 200
    row = response.json()["items"][0]
    assert (
        row["correlation_id"]
        == request.headers["X-Request-ID"]
        == str(first.correlation_id)
    )
    assert write(reader, "PATCH", AUDIT, {"outcome": "altered"}).status_code == 405
    assert AuditEvent.objects.get().outcome == "committed"
    with transaction.atomic():
        params = dict(
            action=first.action,
            target_id=first.target_id,
            org_id=org.pk,
            actor_id=admin.pk,
            correlation_id=first.correlation_id,
        )
        assert record_audit(**params).pk == first.pk
        with pytest.raises(AuditUnavailable):
            record_audit(**(params | {"actor_id": auditor.pk}))
    assert AuditEvent.objects.count() == 1


def test_mandatory_failure_rolls_back_business_and_outbox(tenant):
    _, admin, auditor = tenant
    PlatformGrant.objects.create(user=admin, provisioned_by=auditor)
    client = Client(enforce_csrf_checks=True)
    login(client, admin)
    with patch(
        "apps.security_audit.services.AuditEvent.objects.get_or_create",
        side_effect=DatabaseError("internal fixture"),
    ):
        response = write(
            client, "POST", ORGS, {"code": "rolled-back", "display_name": "Rollback"}
        )
    assert response.status_code == 503
    assert response.json()["code"] == "audit_unavailable"
    assert b"internal fixture" not in response.content
    assert not Organization.objects.filter(code="rolled-back").exists()
    assert Membership.objects.count() == 2
    assert not OutboxEvent.objects.exists()
    assert not AuditEvent.objects.exists()


def test_denial_survives_evidence_failure(caplog):
    logger = logging.getLogger("resqbridge.security")
    logger.addHandler(caplog.handler)
    try:
        with patch(
            "apps.security_audit.services.SecurityEvent.objects.get_or_create",
            side_effect=DatabaseError("private marker"),
        ):
            response = Client().get(AUDIT)
    finally:
        logger.removeHandler(caplog.handler)
    assert response.status_code == 401
    assert (
        f"security_event_persistence_failed request_id={response.headers['X-Request-ID']}"
        in caplog.text
    )
    assert "private marker" not in caplog.text


def test_tc_004_request_bounds():
    client = Client(enforce_csrf_checks=True)
    response = client.generic(
        "POST", AUTH, "x" * 65537, content_type="application/json"
    )
    assert response.status_code == 413
    assert SecurityEvent.objects.get().outcome == "body_too_large"


def test_tc_005_rate_limit_expiry_and_untrusted_header(settings):
    settings.REQUEST_PROTECTION = load_policy(
        {
            "RESQ_RATE_BUDGETS": '{"default":{"source":2,"actor":2,"organization":2}}',
            "RESQ_RATE_WINDOW_SECONDS": "10",
        }
    )
    client = Client()
    with patch("apps.security_audit.rates.timezone.now") as clock:
        from datetime import UTC, datetime

        clock.return_value = datetime.fromtimestamp(101, UTC)
        assert client.get(AUTH).status_code == 401
        assert client.get(AUTH).status_code == 401
        limited = client.get(AUTH, headers={"X-Forwarded-For": "198.51.100.6"})
        assert limited.status_code == 429 and limited["Retry-After"] == "9"
        assert limited.json()["retryable"]
        assert client.get(AUTH, REMOTE_ADDR="192.0.2.11").status_code == 401
        clock.return_value = datetime.fromtimestamp(111, UTC)
        assert client.get(AUTH).status_code == 401
    assert RateCounter.objects.count() == 2


def test_counter_dependency_failure_is_closed():
    with patch(
        "apps.security_audit.middleware.apply_limits",
        side_effect=DatabaseError("internal fixture"),
    ):
        response = Client().get(AUTH)
    assert response.status_code == 503
    assert response.json()["code"] == "protection_unavailable"
    assert b"internal fixture" not in response.content


def test_tc_007_scope_cursor_and_api_contract(tenant):
    org, admin, auditor = tenant
    unrelated = Organization.objects.create(code="unrelated", display_name="Unrelated")
    with transaction.atomic():
        for current_org in [org, org, unrelated, None]:
            record_audit(
                action="account_activated",
                target_id=admin.pk,
                actor_id=admin.pk,
                org_id=current_org.pk if current_org else None,
                correlation_id=uuid4(),
            )
    reader = Client(enforce_csrf_checks=True)
    login(reader, auditor)
    first = reader.get(AUDIT, {"limit": 1})
    assert len(first.json()["items"]) == 1 and first.json()["next_cursor"]
    assert (
        reader.get(AUDIT, headers={"X-Organization-ID": str(unrelated.pk)}).status_code
        == 403
    )
    Membership.objects.create(
        org=unrelated, user=auditor, role="auditor", state="active"
    )
    assert reader.get(AUDIT).status_code == 403
    wrong_cursor = reader.get(
        AUDIT,
        {"cursor": first.json()["next_cursor"]},
        headers={"X-Organization-ID": str(unrelated.pk)},
    )
    assert wrong_cursor.status_code == 400
    selected = reader.get(AUDIT, headers={"X-Organization-ID": str(unrelated.pk)})
    assert len(selected.json()["items"]) == 1
    ordinary = Client(enforce_csrf_checks=True)
    login(ordinary, admin)
    assert ordinary.get(AUDIT).status_code == 403
    assert ordinary.get(SECURITY).status_code == 403
    path = Path(__file__).resolve().parents[2] / "contracts/openapi.yaml"
    schemas = json.loads(path.read_text(encoding="utf-8"))["components"]["schemas"]
    for operation, response in (
        ("API-013", selected),
        ("API-014", reader.get(SECURITY, headers={"X-Organization-ID": str(org.pk)})),
    ):
        assert response.status_code == 200 and response["Cache-Control"] == "no-store"
        schema = schemas[operation + "Result"]
        assert response.json().keys() == set(schema["required"])
        for row in response.json()["items"]:
            assert (
                row.keys()
                <= schema["properties"]["items"]["items"]["properties"].keys()
            )


@pytest.mark.parametrize(
    "values",
    [
        {"RESQ_RATE_WINDOW_SECONDS": "0"},
        {"RESQ_RATE_BUDGETS": "[]"},
        {"RESQ_RATE_BUDGETS": '{"default":{"source":0,"actor":1,"organization":1}}'},
        {"RESQ_RATE_BUDGETS": '{"bogus:GET":{"source":1,"actor":1,"organization":1}}'},
        {"RESQ_TRUSTED_PROXIES": "0.0.0.0/0"},
        {"RESQ_TRUSTED_PROXIES": "malformed"},
    ],
)
def test_tc_008_invalid_configuration(values):
    with pytest.raises(ImproperlyConfigured):
        load_policy(values)


def test_trusted_proxy_selects_first_untrusted_hop_from_right():
    config = load_policy({"RESQ_TRUSTED_PROXIES": "192.0.2.0/24"})
    request = RequestFactory().get(
        AUTH,
        REMOTE_ADDR="192.0.2.10",
        headers={"X-Forwarded-For": "198.51.100.21, 198.51.100.22, 192.0.2.5"},
    )
    assert trusted_source(request, config[2]) == "198.51.100.22"
    request = RequestFactory().get(AUTH, REMOTE_ADDR="192.0.2.10")
    with pytest.raises(ValueError):
        trusted_source(request, config[2])


def test_explicit_host_policy():
    assert load_allowed_hosts({"RESQ_ALLOWED_HOSTS": "localhost,api,[::1]"}) == [
        "localhost",
        "api",
        "[::1]",
    ]
    for value in ("*", ".example.test", "https://example.test", "localhost,"):
        with pytest.raises(ImproperlyConfigured):
            load_allowed_hosts({"RESQ_ALLOWED_HOSTS": value})
