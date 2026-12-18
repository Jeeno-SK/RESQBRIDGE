import json
from datetime import UTC, datetime, timedelta
from secrets import token_urlsafe
from unittest.mock import patch
from uuid import uuid4

import pytest
from django.core.exceptions import ImproperlyConfigured
from django.core.management import call_command
from django.db import DatabaseError
from django.test import Client

from apps.identity.models import Membership, Organization, User
from apps.incident_reconciliation.matching import compare
from apps.incident_reconciliation.models import (
    Incident,
    IncidentEvent,
    MatchCandidate,
    ReportLink,
)
from apps.incident_reconciliation.policy import match_limits
from apps.incident_reconciliation.selectors import select_incident
from apps.security_audit.models import AuditEvent
from apps.witness_reporting.models import Report
from common.outbox.models import OutboxEvent

from .test_identity import PASSWORD, login
from .test_witness_reporting import send

pytestmark = pytest.mark.django_db
BASE = "/api/v1/incidents/"
ANCHOR_TIME = datetime(2026, 12, 18, tzinfo=UTC)


def write(client, url, value, *, method="post", version=None):
    token = client.get("/api/v1/auth/csrf/", secure=True).json()["csrf_token"]
    headers = {"X-CSRFToken": token, "Referer": "https://testserver/"}
    if version is not None:
        headers["If-Match"] = f'"{version}"'
    return getattr(client, method)(
        url,
        json.dumps(value),
        content_type="application/json",
        secure=True,
        headers=headers,
    )


def witness(**overrides):
    payload = {
        "client_uuid": str(uuid4()),
        "description": "Synthetic witness",
        "language": "en",
        "source": "manual",
        "point": [0, 0],
        "accuracy_m": 10,
        "observed_at": ANCHOR_TIME.isoformat(),
        "location_note": "Road A",
        "hazards": "Reported debris",
        "victim_estimate": 1,
    } | overrides
    payload = {key: value for key, value in payload.items() if value is not None}
    client = Client(enforce_csrf_checks=True)
    response = send(client, values=payload, proof=token_urlsafe(32))
    assert response.status_code == 201
    return response.json()["report_id"]


@pytest.fixture
def case():
    org = Organization.objects.create(
        code="incident", display_name="Incident", intake=True
    )
    actor = User.objects.create_user("reviewer", PASSWORD)
    Membership.objects.create(org=org, user=actor, role="dispatcher", state="active")
    client = Client(enforce_csrf_checks=True)
    login(client, actor)
    report = witness()
    obs = write(
        client,
        "/api/v1/location-observations/",
        {"source": "report", "report_id": report},
    )
    assert obs.status_code == 201
    resolved = write(
        client,
        f"/api/v1/location-observations/{obs.json()['id']}/resolutions/",
        {
            "point": [0, 0],
            "accuracy_m": 10,
            "rationale": "Synthetic anchor",
        },
    )
    assert resolved.status_code == 201
    return org, actor, client, report, resolved.json()["id"]


def test_matching_scope_boundaries_and_partial_evidence(case):
    org, _, client, _, resolution_id = case
    assert Client().get(BASE, secure=True).status_code == 401
    assert (
        client.post(BASE, {}, content_type="application/json", secure=True).status_code
        == 403
    )
    assert not Incident.objects.exists()
    nearby = witness(
        point=[0.001, 0],
        observed_at=(ANCHOR_TIME + timedelta(minutes=30)).isoformat(),
        location_note="Road B",
        hazards="Reported smoke",
        victim_estimate=2,
    )
    distant = witness(point=[0.003, 0], accuracy_m=99999999)
    late = witness(
        observed_at=(ANCHOR_TIME + timedelta(minutes=30, seconds=1)).isoformat()
    )
    missing_clock = witness(point=[0.001, 0], observed_at=None)
    missing_point = witness(point=None, accuracy_m=None, source="unknown")
    both_missing = witness(
        point=None, accuracy_m=None, observed_at=None, source="unknown"
    )
    unrelated_partial = witness(
        observed_at=None, location_note="Road C", hazards="Other"
    )
    other = Organization.objects.create(code="other", display_name="Other")
    owner = User.objects.create_user("foreign-reporter", PASSWORD)
    Membership.objects.create(org=other, user=owner, role="reporter", state="active")
    foreign_client = Client(enforce_csrf_checks=True)
    login(foreign_client, owner)
    assert foreign_client.get(BASE, secure=True).status_code == 403
    foreign = send(
        foreign_client,
        proof=None,
        values={
            "client_uuid": str(uuid4()),
            "description": "Synthetic foreign report",
            "language": "en",
            "source": "manual",
            "point": [0, 0],
            "observed_at": ANCHOR_TIME.isoformat(),
        },
    ).json()["report_id"]

    created = write(client, BASE, {"resolution_id": resolution_id})
    assert created.status_code == 201
    incident_id = created.json()["id"]
    assert client.get(BASE, secure=True).json()["items"] == [created.json()]
    assert (
        write(client, BASE, {"resolution_id": resolution_id}).json()["id"]
        == incident_id
    )
    url = f"{BASE}{incident_id}/match-candidates/"
    matches = {
        row["report_id"]: row for row in client.get(url, secure=True).json()["items"]
    }
    assert set(matches) == {nearby, missing_clock, missing_point}
    assert not {distant, late, both_missing, unrelated_partial, foreign}.intersection(
        matches
    )
    assert matches[nearby]["time_difference_s"] == 1800
    assert matches[nearby]["distance_limit_m"] == 250
    assert matches[nearby]["time_limit_s"] == 1800
    assert matches[nearby]["anchor_resolution_id"] == resolution_id
    assert matches[nearby]["conflicts"] == [
        "location_note",
        "hazards",
        "victim_estimate",
        "coordinates",
    ]
    assert matches[missing_clock]["missing"] == ["timestamp"]
    assert matches[missing_point]["missing"] == ["coordinates"]
    assert client.get(url, secure=True).json()["items"]
    assert not ReportLink.objects.exists()
    assert MatchCandidate.objects.filter(org=org).count() == 3


def test_human_link_history_rollback_and_closure(case):
    org, actor, client, seed, resolution_id = case
    report = witness(point=[0.001, 0], location_note="Road B")
    incident = write(client, BASE, {"resolution_id": resolution_id}).json()
    url = f"{BASE}{incident['id']}/"
    link_url = url + "report-links/"
    candidate = client.get(url + "match-candidates/", secure=True).json()["items"][0]
    candidate_url = f"/api/v1/match-candidates/{candidate['id']}/"
    assert (
        write(
            client, candidate_url, {"state": "accepted"}, method="patch", version=1
        ).status_code
        == 409
    )
    assert (
        write(client, url, {"state": "under_review"}, method="patch").status_code == 428
    )
    assert (
        write(
            client, url, {"state": "under_review"}, method="patch", version=2
        ).status_code
        == 412
    )
    assert (
        write(
            client, url, {"state": "under_review"}, method="patch", version=1
        ).status_code
        == 200
    )
    assert (
        write(client, url, {"state": "verified"}, method="patch", version=2).status_code
        == 409
    )
    first = write(
        client, link_url, {"report_id": seed, "reason": "Original evidence"}
    ).json()
    second = write(
        client, link_url, {"report_id": report, "reason": "Compare observations"}
    ).json()
    assert (
        write(
            client, link_url, {"report_id": report, "reason": "Compare observations"}
        ).json()
        == second
    )
    assert (
        write(
            client, candidate_url, {"state": "accepted"}, method="patch", version=1
        ).status_code
        == 200
    )
    assert (
        write(
            client, candidate_url, {"state": "rejected"}, method="patch", version=1
        ).status_code
        == 412
    )
    unlink = f"/api/v1/incident-reports/{second['id']}/unlink/"
    with patch(
        "apps.security_audit.services.AuditEvent.objects.get_or_create",
        side_effect=DatabaseError("fixture"),
    ):
        assert (
            write(client, unlink, {"unlink_reason": "Incorrect"}, version=1).status_code
            == 503
        )
    assert ReportLink.objects.filter(unlinked_at__isnull=True).count() == 2
    assert (
        write(client, unlink, {"unlink_reason": "Incorrect"}, version=1).status_code
        == 200
    )
    assert (
        write(client, unlink, {"unlink_reason": "Again"}, version=2).status_code == 409
    )
    detail = client.get(url, secure=True)
    assert detail["Cache-Control"] == "no-store"
    data = detail.json()
    assert {
        link["id"] for link in data["report_links"] if link["unlinked_at"] is None
    } == {first["id"]}
    assert data["report_links"][1]["provenance"]["location_note"] == "Road B"
    assert data["reconciliation_history"][0]["state"] == "accepted"
    assert [item["event_type"] for item in data["history"]] == [
        "incident_opened",
        "incident_transitioned",
        "report_linked",
        "report_linked",
        "candidate_reviewed",
        "report_unlinked",
    ]
    assert select_incident(actor, org.pk, incident["id"]) == data
    restored = write(
        client, link_url, {"report_id": report, "reason": "New review"}
    ).json()
    assert restored["id"] != second["id"]
    assert Report.objects.get(pk=report).location_note == "Road B"
    assert OutboxEvent.objects.filter(event_type="ReportUnlinked").count() == 1
    assert AuditEvent.objects.filter(action="report_unlinked").get().metadata == {}

    for state, version in (("verified", 7), ("resolved", 8)):
        assert (
            write(
                client, url, {"state": state}, method="patch", version=version
            ).status_code
            == 200
        )
    with patch("apps.incident_reconciliation.closure._assignment_check", None):
        closure = write(client, url, {"state": "closed"}, method="patch", version=9)
    assert (
        closure.status_code == 409
        and closure.json()["code"] == "assignment_check_unavailable"
    )
    assert Incident.objects.get().state == "resolved"

    other = Organization.objects.create(code="foreign", display_name="Foreign")
    outsider = User.objects.create_user("outsider", PASSWORD)
    Membership.objects.create(
        org=other, user=outsider, role="dispatcher", state="active"
    )
    foreign_client = Client(enforce_csrf_checks=True)
    login(foreign_client, outsider)
    assert foreign_client.get(url, secure=True).status_code == 404
    assert foreign_client.get(url + "match-candidates/", secure=True).status_code == 404
    assert (
        write(
            foreign_client, url, {"state": "closed"}, method="patch", version=9
        ).status_code
        == 404
    )
    assert (
        write(foreign_client, BASE, {"resolution_id": resolution_id}).status_code == 404
    )
    assert select_incident(outsider, org.pk, incident["id"]) is None


def test_numeric_boundaries_settings_and_read_only_candidates(case):
    org, actor, client, _, resolution_id = case
    incident = write(client, BASE, {"resolution_id": resolution_id}).json()
    matching = {
        "id": uuid4(),
        "point": "POINT(0 0)",
        "observed_at": ANCHOR_TIME,
        "location_note": "Road A",
        "hazards": None,
        "victim_estimate": None,
        "accuracy_m": 99999999,
    }
    assert (
        compare(matching, matching | {"distance_m": 250}, 250, 1800)["distance_m"]
        == 250
    )
    assert compare(matching, matching | {"distance_m": 250.001}, 250, 1800) is None
    assert match_limits({}) == (250, 1800)
    with pytest.raises(ImproperlyConfigured):
        match_limits({"RESQ_MATCH_METRES": "inf"})
    late_arrival = witness()
    url = f"{BASE}{incident['id']}/"
    assert client.get(url + "match-candidates/", secure=True).json()["items"] == []
    assert (
        write(
            client, url, {"state": "under_review"}, method="patch", version=1
        ).status_code
        == 200
    )
    assert (
        client.get(url + "match-candidates/", secure=True).json()["items"][0][
            "report_id"
        ]
        == late_arrival
    )
    assert IncidentEvent.objects.count() == 2
    another = witness()
    call_command(
        "refresh_incident_candidates", str(actor.pk), str(org.pk), incident["id"]
    )
    assert {
        item["report_id"]
        for item in client.get(url + "match-candidates/", secure=True).json()["items"]
    } == {late_arrival, another}
