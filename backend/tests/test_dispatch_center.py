import json
from pathlib import Path
from unittest.mock import patch
from uuid import uuid4

import pytest
from django.test import Client
from django.urls import resolve
from django.utils import timezone

from apps.dispatch_center.models import DispatchDecision
from apps.identity.models import Membership, Organization, User
from apps.incident_reconciliation.models import Incident
from apps.security_audit.models import AuditEvent
from common.outbox.models import OutboxEvent

from .test_identity import PASSWORD
from .test_incident_reconciliation import BASE, witness, write
from .test_incident_reconciliation import case as case

pytestmark = pytest.mark.django_db
QUEUE = "/api/v1/dispatch/queue/"


def test_scoped_queue_and_cursor(case):
    org, _, client, _, _ = case
    first = write(client, BASE, {}).json()
    second = write(client, BASE, {}).json()
    other = Organization.objects.create(code="other", display_name="Other")
    foreign_actor = User.objects.create_user("foreign", PASSWORD)
    foreign = Incident.objects.create(org=other, opened_by=foreign_actor)

    response = client.get(QUEUE, {"limit": 1}, secure=True).json()
    assert response["counts"] == {"new": 2}
    assert [row["id"] for row in response["items"]] == [second["id"]]
    cursor = response["next_cursor"]
    response = client.get(QUEUE, {"limit": 1, "cursor": cursor}, secure=True).json()
    assert [row["id"] for row in response["items"]] == [first["id"]]
    assert response["next_cursor"] is None
    assert (
        client.get(QUEUE, {"cursor": cursor, "sort": "oldest"}, secure=True).status_code
        == 400
    )
    assert (
        client.get(QUEUE, {"sort": "oldest", "limit": 1}, secure=True).json()["items"][
            0
        ]["id"]
        == first["id"]
    )
    assert client.get(QUEUE, {"q": first["id"]}, secure=True).json()["items"] == [first]
    for field in ("q", "state"):
        value = str(foreign.pk) if field == "q" else "verified"
        assert client.get(QUEUE, {field: value}, secure=True).json()["items"] == []
    foreign_url = f"{BASE}{foreign.pk}/"
    attempted = {
        "decision": "No effect",
        "rationale": "Outside scope",
        "operation_id": str(uuid4()),
    }
    assert (
        write(client, foreign_url + "decisions/", attempted, version=1).status_code
        == 404
    )
    assert not DispatchDecision.objects.exists()
    for endpoint in ("timeline", "provenance"):
        assert (
            client.get(f"{BASE}{foreign.pk}/{endpoint}/", secure=True).status_code
            == 404
        )
    assert Client().get(QUEUE, secure=True).status_code == 401
    Membership.objects.filter(org=org).update(state="suspended")
    assert client.get(QUEUE, secure=True).status_code == 403
    Membership.objects.filter(org=org).update(state="active", role="reporter")
    assert client.get(QUEUE, secure=True).status_code == 403
    session = client.session
    session["issued"] = session["seen"] = int(timezone.now().timestamp()) - 1801
    session.save()
    assert client.get(QUEUE, secure=True).status_code == 401


def assert_contract(operation, path, result):
    contract = json.loads(
        (Path(__file__).resolve().parents[2] / "contracts/openapi.yaml").read_text(
            encoding="utf-8"
        )
    )
    schema = contract["components"]["schemas"][f"API-{operation}Result"]
    assert set(schema["required"]) <= result.keys() <= schema["properties"].keys()
    assert resolve(path).func.__module__ == "apps.dispatch_center.views"


def test_synthetic_dispatch_workflow(case):
    org, actor, client, report, resolution = case
    neighbour = witness(point=[0.001, 0], location_note="Conflicting synthetic road")
    incident = write(client, BASE, {"resolution_id": resolution}).json()
    url = f"{BASE}{incident['id']}/"
    candidates = client.get(url + "match-candidates/", secure=True).json()["items"]
    candidate = next(row for row in candidates if row["report_id"] == neighbour)
    assert "location_note" in candidate["conflicts"]
    for report_id in (report, neighbour):
        assert (
            write(
                client,
                url + "report-links/",
                {"report_id": report_id, "reason": "Compare originals"},
            ).status_code
            == 201
        )
    assert (
        write(
            client,
            f"/api/v1/match-candidates/{candidate['id']}/",
            {"state": "accepted"},
            method="patch",
            version=candidate["version"],
        ).status_code
        == 200
    )

    detail = client.get(url, secure=True).json()
    queue = client.get(QUEUE, secure=True).json()
    assert queue["items"][0]["id"] == incident["id"]
    assert_contract("054", QUEUE, queue)
    provenance = client.get(url + "provenance/", secure=True).json()
    assert_contract("056", url + "provenance/", provenance)
    assert provenance["resolution"]["id"] == resolution
    assert {row["report_id"] for row in provenance["report_links"]} == {
        report,
        neighbour,
    }
    assert provenance["reconciliation_history"][0]["state"] == "accepted"

    payload = {
        "decision": "Review synthetic coordination",
        "rationale": " Compare both road reports. ",
        "operation_id": str(uuid4()),
    }
    post = url + "decisions/"
    assert (
        client.post(
            post, payload, content_type="application/json", secure=True
        ).status_code
        == 403
    )
    assert write(client, post, payload).status_code == 428
    assert write(client, post, payload, version=0).status_code == 412
    assert (
        write(
            client, post, payload | {"rationale": " "}, version=detail["version"]
        ).status_code
        == 422
    )
    assert (
        write(
            client,
            post,
            payload | {"rationale": "invalid\x00text"},
            version=detail["version"],
        ).status_code
        == 422
    )
    assert not DispatchDecision.objects.exists()
    with patch("apps.dispatch_center.services.append_outbox", side_effect=RuntimeError):
        with pytest.raises(RuntimeError):
            write(client, post, payload, version=detail["version"])
    assert not DispatchDecision.objects.exists()
    assert not AuditEvent.objects.filter(action="dispatch_decision_recorded").exists()

    response = write(client, post, payload, version=detail["version"])
    assert response.status_code == 201
    result = response.json()
    assert_contract("057", post, result)
    assert result["rationale"] == payload["rationale"]
    assert result["actor_id"] == str(actor.pk)
    assert result["simulated"] is True
    assert write(client, post, payload, version=0).json() == result
    assert (
        write(
            client, post, payload | {"decision": "Different"}, version=detail["version"]
        ).status_code
        == 409
    )
    assert DispatchDecision.objects.count() == 1
    assert (
        AuditEvent.objects.filter(
            org_id=org.pk, action="dispatch_decision_recorded", target_id=result["id"]
        ).count()
        == 1
    )
    assert (
        OutboxEvent.objects.filter(
            event_type="DispatchDecisionRecorded", aggregate_id=result["id"]
        ).count()
        == 1
    )
    timeline = client.get(url + "timeline/", secure=True).json()
    assert_contract("055", url + "timeline/", timeline)
    assert timeline["history"] == detail["history"]
    assert timeline["decisions"] == [result]
    assert client.get(url, secure=True).json() == detail
