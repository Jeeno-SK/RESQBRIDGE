import json
from pathlib import Path
from unittest.mock import patch
from uuid import UUID, uuid4

import pytest
from django.test import Client
from django.urls import include, path

from apps.hazard_intelligence.models import HazardObservation
from apps.identity.models import Membership, Organization, User
from apps.incident_reconciliation.models import Incident
from apps.incident_reconciliation.services import link_report, transition
from apps.security_audit.models import AuditEvent
from common.audit import AuditUnavailable
from common.outbox.models import OutboxEvent
from common.outbox.profiles import consumer_obligations
from config.urls import urlpatterns as core_urls

from .test_identity import PASSWORD, login
from .test_incident_reconciliation import case, write  # noqa: F401

urlpatterns = [*core_urls, path("api/v1/", include("apps.hazard_intelligence.urls"))]
pytestmark = pytest.mark.django_db
HAZARDS = "/api/v1/hazard-observations/"


@pytest.fixture(autouse=True)
def release(settings):
    settings.ROOT_URLCONF = __name__
    settings.OUTBOX_RELEASE_PROFILE = "m08"


def observation(incident, **updates):
    return {
        "incident_id": str(incident.pk),
        "source": "Synthetic scene witness",
        "statement": "Synthetic debris reported near the shoulder",
        "observed_at": "2026-12-18T07:45:00+05:30",
    } | updates


def contract(operation, result):
    path = Path(__file__).resolve().parents[2] / "contracts/openapi.yaml"
    schema = json.loads(path.read_text(encoding="utf-8"))["components"]["schemas"][
        f"API-{operation}Result"
    ]
    if operation == "036":
        assert set(result) == {"items", "next_cursor"}
        return all(
            matches(schema["properties"]["items"]["items"], row)
            for row in result["items"]
        )
    return matches(schema, result)


def matches(schema, result):
    return set(schema["required"]) <= result.keys() <= schema["properties"].keys()


def test_report_review_correction_and_contracts(case):  # noqa: F811
    org, actor, client, report, _ = case
    incident = Incident.objects.create(org=org, opened_by=actor)
    transition(actor, org.pk, incident.pk, 1, "under_review", None, uuid4())
    link_report(actor, org.pk, incident.pk, UUID(report), "Synthetic source", uuid4())
    response = write(client, HAZARDS, observation(incident, report_id=report))
    assert response.status_code == 201 and response["ETag"] == '"1"'
    first = response.json()
    assert contract("035", first) and first["report_id"] == report
    assert first["observed_at"] == "2026-12-18T02:15:00+00:00"
    second = write(
        client, HAZARDS, observation(incident, statement="No synthetic debris reported")
    ).json()
    review_url = f"{HAZARDS}{first['id']}/"
    assert (
        write(client, review_url, {"state": "reviewed"}, method="patch").status_code
        == 428
    )
    response = write(
        client, review_url, {"state": "reviewed"}, method="patch", version=1
    )
    assert response.status_code == 200 and response["ETag"] == '"2"'
    reviewed = response.json()
    assert contract("037", reviewed) and reviewed["reviewed_at"]
    assert {**reviewed, "state": "reported", "version": 1, "reviewed_at": None} == first
    assert (
        write(
            client, review_url, {"state": "disputed"}, method="patch", version=1
        ).status_code
        == 412
    )
    assert (
        write(
            client, review_url, {"state": "disputed"}, method="patch", version=2
        ).status_code
        == 409
    )
    correction = write(
        client,
        HAZARDS,
        observation(
            incident,
            statement="Synthetic corrected observation",
            supersedes_id=first["id"],
        ),
    ).json()
    listing = client.get(HAZARDS, {"incident_id": incident.pk, "limit": 2}).json()
    assert contract("036", listing) and listing["items"] == [reviewed, second]
    next_page = client.get(
        HAZARDS, {"incident_id": incident.pk, "cursor": listing["next_cursor"]}
    ).json()
    assert next_page["items"] == [correction]
    assert (
        correction["supersedes_id"] == first["id"]
        and correction["state"] == second["state"] == "reported"
    )
    assert HazardObservation.objects.get(pk=first["id"]).reviewer_id == actor.pk
    assert OutboxEvent.objects.filter(event_type="HazardReported").count() == 3
    assert OutboxEvent.objects.get(event_type="HazardReviewed").payload == {
        "hazard_id": first["id"]
    }
    assert AuditEvent.objects.get(action="hazard_reviewed").metadata == {}


def test_scope_failures_and_atomicity(case):  # noqa: F811
    org, actor, client, report, _ = case
    incident = Incident.objects.create(org=org, opened_by=actor)
    other = Organization.objects.create(code="foreign", display_name="Foreign")
    foreign = User.objects.create_user("foreign-dispatch", PASSWORD)
    Membership.objects.create(
        org=other, user=foreign, role="dispatcher", state="active"
    )
    foreign_incident = Incident.objects.create(org=other, opened_by=foreign)
    denied = Client(enforce_csrf_checks=True)
    login(denied, foreign)
    row = write(client, HAZARDS, observation(incident)).json()
    assert Client().get(HAZARDS).status_code == 401
    assert denied.get(HAZARDS).json()["items"] == []
    assert denied.get(HAZARDS, {"incident_id": incident.pk}).status_code == 404
    assert (
        write(
            denied,
            f"{HAZARDS}{row['id']}/",
            {"state": "reviewed"},
            method="patch",
            version=1,
        ).status_code
        == 404
    )
    assert write(client, HAZARDS, observation(foreign_incident)).status_code == 404
    assert (
        write(
            denied, HAZARDS, observation(foreign_incident, supersedes_id=row["id"])
        ).status_code
        == 404
    )
    assert (
        write(client, HAZARDS, observation(incident, report_id=report)).status_code
        == 404
    )
    assert (
        write(
            client, HAZARDS, observation(incident, observed_at="2026-12-18T12:00:00")
        ).status_code
        == 422
    )
    assert (
        write(client, HAZARDS, observation(incident, statement="   ")).status_code
        == 422
    )
    assert (
        client.post(
            HAZARDS, observation(incident), content_type="application/json"
        ).status_code
        == 403
    )
    with patch(
        "apps.hazard_intelligence.services.record_audit", side_effect=AuditUnavailable
    ):
        assert write(client, HAZARDS, observation(incident)).status_code == 503
    assert (
        HazardObservation.objects.count()
        == OutboxEvent.objects.filter(event_type="HazardReported").count()
        == 1
    )
    Membership.objects.filter(org_id=org.pk, user=actor).update(state="suspended")
    assert client.get(HAZARDS).status_code == 403
    assert consumer_obligations(
        "MessageDeliveryChanged", 1, "m08"
    ) == consumer_obligations("MessageDeliveryChanged", 1, "mvp")
