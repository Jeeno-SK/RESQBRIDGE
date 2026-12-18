from unittest.mock import patch
from uuid import uuid4

import pytest
from django.test import Client

from apps.identity.models import Membership, Organization, User
from apps.resource_coordination.models import Assignment, ResourceStatusEvent
from apps.security_audit.models import AuditEvent
from common.audit import AuditUnavailable
from common.outbox.models import OutboxEvent

from .test_identity import PASSWORD, login
from .test_incident_reconciliation import BASE, write
from .test_incident_reconciliation import case as case

pytestmark = pytest.mark.django_db
RESOURCES = "/api/v1/resources/"
ASSIGNMENTS = "/api/v1/assignments/"


@pytest.fixture
def assignment_context(case):
    org, dispatcher, sender, report, resolution = case
    incident = write(sender, BASE, {"resolution_id": resolution}).json()
    url = f"{BASE}{incident['id']}/"
    assert (
        write(
            sender,
            url + "report-links/",
            {"report_id": report, "reason": "Review synthetic evidence"},
        ).status_code
        == 201
    )
    row = sender.get(url, secure=True).json()
    row = write(
        sender, url, {"state": "under_review"}, method="patch", version=row["version"]
    ).json()
    row = write(
        sender, url, {"state": "verified"}, method="patch", version=row["version"]
    ).json()
    decision = write(
        sender,
        url + "decisions/",
        {
            "decision": "Coordinate synthetic resource",
            "rationale": "Human review",
            "operation_id": str(uuid4()),
        },
        version=row["version"],
    ).json()
    responder = User.objects.create_user("responder", PASSWORD)
    member = Membership.objects.create(
        org=org, user=responder, state="active", role="responder"
    )
    receiver = Client(enforce_csrf_checks=True)
    login(receiver, responder)
    return org, dispatcher, sender, receiver, member, row, decision


def patch_state(client, url, state, version):
    return write(client, url, {"state": state}, method="patch", version=version)


def test_complete_assignment_with_closure(assignment_context):
    org, dispatcher, sender, receiver, member, incident, decision = assignment_context
    resource = write(
        sender, RESOURCES, {"code": "SIM-01", "category": "ambulance"}
    ).json()
    assert resource["simulated"] and resource["available_for_reservation"]
    resource_url = f"{RESOURCES}{resource['id']}/"
    assert patch_state(sender, resource_url, "offline", 1).json()["state"] == "offline"
    assert (
        sender.get(RESOURCES, secure=True).json()["items"][0][
            "available_for_reservation"
        ]
        is False
    )
    assert patch_state(sender, resource_url, "available", 1).status_code == 412
    assert patch_state(sender, resource_url, "available", 2).json()[
        "available_for_reservation"
    ]
    body = {
        "resource_id": resource["id"],
        "decision_id": decision["id"],
        "responder_id": str(member.pk),
    }
    assert write(receiver, ASSIGNMENTS, body).status_code == 403
    proposed = write(sender, ASSIGNMENTS, body)
    assert proposed.status_code == 201 and proposed.json()["state"] == "proposed"
    assert write(sender, ASSIGNMENTS, body).json() == proposed.json()
    url = f"{ASSIGNMENTS}{proposed.json()['id']}/"
    assert Assignment.objects.count() == 1
    assert patch_state(receiver, url, "accepted", 1).status_code == 409
    assert patch_state(receiver, url, "reserved", 1).status_code == 403
    with patch(
        "apps.resource_coordination.services.record_audit", side_effect=AuditUnavailable
    ):
        assert patch_state(sender, url, "reserved", 1).status_code == 503
    assert Assignment.objects.get().state == "proposed"
    assert not OutboxEvent.objects.filter(event_type="ResourceReserved").exists()
    assert patch_state(sender, url, "reserved", 1).json()["state"] == "reserved"
    reserved = receiver.get(url, secure=True).json()
    assert reserved["accepted_at"] is None and "accepted" in reserved["allowed_states"]
    item = sender.get(RESOURCES, secure=True).json()["items"][0]
    assert (
        not item["available_for_reservation"]
        and item["active_assignment_id"] == proposed.json()["id"]
    )
    assert patch_state(sender, url, "accepted", 2).status_code == 403
    assert patch_state(receiver, url, "accepted", 2).json()["state"] == "accepted"
    assert patch_state(receiver, url, "accepted", 2).json()["state"] == "accepted"
    assert patch_state(receiver, url, "completed", 3).status_code == 409
    assert patch_state(receiver, url, "active", 3).json()["state"] == "active"

    incident_url = f"{BASE}{incident['id']}/"
    resolved = patch_state(sender, incident_url, "resolved", incident["version"]).json()
    blocked = patch_state(sender, incident_url, "closed", resolved["version"])
    assert blocked.status_code == 409 and blocked.json()["code"] == "open_assignments"
    assert patch_state(receiver, url, "completed", 4).json()["state"] == "completed"
    assert sender.get(url, secure=True).json()["accepted_by"] == str(member.user_id)
    assert sender.get(RESOURCES, secure=True).json()["items"][0][
        "available_for_reservation"
    ]
    assert (
        patch_state(sender, incident_url, "closed", resolved["version"]).json()["state"]
        == "closed"
    )
    history = sender.get(resource_url + "history/", secure=True).json()["items"]
    assert [row["state"] for row in history] == [
        "available",
        "offline",
        "available",
        "proposed",
        "reserved",
        "accepted",
        "active",
        "completed",
    ]
    assert history[4]["actor_id"] == str(dispatcher.pk)
    assert history[-1]["actor_id"] == str(member.user_id)
    assert AuditEvent.objects.filter(org=org, action="assignment_changed").count() == 5
    assert OutboxEvent.objects.filter(event_type="ResourceReserved").count() == 1
    assert OutboxEvent.objects.filter(event_type="AssignmentChanged").count() == 4
    assert ResourceStatusEvent.objects.count() == 8


def test_scope_conflict_release_and_rereservation(assignment_context):
    org, _, sender, receiver, member, incident, decision = assignment_context
    foreign = Organization.objects.create(code="foreign", display_name="Foreign")
    outsider = User.objects.create_user("outsider", PASSWORD)
    wrong = Membership.objects.create(
        org=foreign, user=outsider, state="active", role="responder"
    )
    foreign_session = Client(enforce_csrf_checks=True)
    login(foreign_session, outsider)
    same_tenant_user = User.objects.create_user("other-responder", PASSWORD)
    Membership.objects.create(
        org=org, user=same_tenant_user, state="active", role="responder"
    )
    same_tenant = Client(enforce_csrf_checks=True)
    login(same_tenant, same_tenant_user)
    resource = write(
        sender, RESOURCES, {"code": "SIM-02", "category": "ambulance"}
    ).json()
    body = {
        "resource_id": resource["id"],
        "decision_id": decision["id"],
        "responder_id": str(member.pk),
    }
    assert (
        write(sender, ASSIGNMENTS, body | {"responder_id": str(wrong.pk)}).status_code
        == 404
    )
    another = write(
        sender,
        f"{BASE}{incident['id']}/decisions/",
        {
            "decision": "Second synthetic review",
            "rationale": "Compare",
            "operation_id": str(uuid4()),
        },
        version=incident["version"],
    ).json()
    first = write(sender, ASSIGNMENTS, body).json()
    second = write(sender, ASSIGNMENTS, body | {"decision_id": another["id"]}).json()
    first_url = f"{ASSIGNMENTS}{first['id']}/"
    second_url = f"{ASSIGNMENTS}{second['id']}/"
    assert patch_state(sender, first_url, "reserved", 1).status_code == 200
    conflict = patch_state(sender, second_url, "reserved", 1)
    assert (
        conflict.status_code == 409
        and conflict.json()["code"] == "resource_unavailable"
    )
    assert sender.get(second_url, secure=True).json()["state"] == "proposed"
    for client in (foreign_session, same_tenant):
        assert client.get(first_url, secure=True).status_code == 404
        assert patch_state(client, first_url, "accepted", 2).status_code == 404
    assert receiver.get(RESOURCES, secure=True).status_code == 403
    resource_url = f"{RESOURCES}{resource['id']}/"
    listed = sender.get(RESOURCES, secure=True).json()["items"][0]
    assert listed["version"] == resource["version"] + 1
    offline = patch_state(sender, resource_url, "offline", listed["version"]).json()
    assert offline["active_assignment_id"] == first["id"]
    assert patch_state(receiver, first_url, "declined", 2).status_code == 200
    released = sender.get(RESOURCES, secure=True).json()["items"][0]
    assert released["state"] == "offline"
    assert (
        not released["available_for_reservation"]
        and released["active_assignment_id"] is None
    )
    assert patch_state(sender, second_url, "reserved", 1).status_code == 409
    assert patch_state(sender, resource_url, "available", released["version"]).json()[
        "available_for_reservation"
    ]
    assert patch_state(sender, second_url, "reserved", 1).status_code == 200
    Membership.objects.filter(pk=member.pk).update(state="suspended")
    assert receiver.get(second_url, secure=True).status_code == 404
    assert patch_state(receiver, second_url, "accepted", 2).status_code == 404
