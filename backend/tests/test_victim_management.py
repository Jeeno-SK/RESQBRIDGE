import json
from datetime import timedelta
from pathlib import Path
from unittest.mock import patch
from uuid import uuid4

import pytest
from django.db import IntegrityError, transaction
from django.test import Client
from django.urls import include, path
from django.utils import timezone

from apps.identity.models import Membership, Organization, User
from apps.incident_reconciliation.models import Incident
from apps.security_audit.models import AuditEvent
from apps.victim_management.models import Victim, VictimObservation
from common.audit import AuditUnavailable
from common.outbox.models import OutboxEvent
from common.outbox.profiles import consumer_obligations
from config.urls import urlpatterns as core_urls

from .test_identity import PASSWORD, login
from .test_incident_reconciliation import case as case
from .test_incident_reconciliation import write
from .test_resource_coordination import assignment_context as assignment_context
from .test_resource_coordination import patch_state

pytestmark = pytest.mark.django_db
VICTIMS = "/api/v1/victims/"
urlpatterns = [*core_urls, path("api/v1/", include("apps.victim_management.urls"))]


@pytest.fixture(autouse=True)
def release(settings):
    settings.ROOT_URLCONF = __name__
    settings.OUTBOX_RELEASE_PROFILE = "m09"


def contract(operation, result):
    path = Path(__file__).resolve().parents[2] / "contracts/openapi.yaml"
    schemas = json.loads(path.read_text(encoding="utf8"))["components"]["schemas"]
    schema = schemas[f"API-{operation}Result"]

    def matches(schema, row):
        return set(schema["required"]) <= row.keys() <= schema["properties"].keys()

    assert matches(schema, result)
    if operation == "092":
        assert all(matches(schemas["API-039Result"], row) for row in result["items"])
    if operation == "041":
        assert all(
            matches(schema["properties"]["items"]["items"], row)
            for row in result["items"]
        )


def note_payload(incident_id, text="Synthetic observer noted an orange tag"):
    return {
        "incident_id": str(incident_id),
        "observed_at": "2026-12-18T07:00:00+05:30",
        "observation": text,
    }


def test_scoped_api_history_and_rollback(case):
    org, actor, client, _, _ = case
    incident = Incident.objects.create(org=org, opened_by=actor)
    other = Incident.objects.create(org=org, opened_by=actor)
    foreign_org = Organization.objects.create(
        code="m09-outside", display_name="Synthetic outside"
    )
    foreign_incident = Incident.objects.create(org=foreign_org, opened_by=actor)
    rows = []
    for alias in ("SIM-A", "SIM-B"):
        response = write(
            client, VICTIMS, {"incident_id": str(incident.pk), "alias": alias}
        )
        assert response.status_code == 201
        rows.append(response.json())
        contract("038", rows[-1])
    assert len({row["id"] for row in rows}) == 2
    assert (
        write(
            client, VICTIMS, {"incident_id": str(incident.pk), "alias": " SIM-A "}
        ).status_code
        == 409
    )
    assert (
        write(
            client, VICTIMS, {"incident_id": str(foreign_incident.pk), "alias": "SIM-C"}
        ).status_code
        == 404
    )
    assert write(client, VICTIMS, {"incident_id": str(incident.pk)}).status_code == 422
    first, second = [f"{VICTIMS}{row['id']}/" for row in rows]
    listing = client.get(VICTIMS, {"incident_id": incident.pk, "limit": 1}).json()
    contract("092", listing)
    assert listing["items"] == [rows[0]]
    cursor = listing["next_cursor"]
    assert client.get(VICTIMS, {"incident_id": incident.pk, "cursor": cursor}).json()[
        "items"
    ] == [rows[1]]
    assert (
        client.get(VICTIMS, {"incident_id": other.pk, "cursor": cursor}).status_code
        == 400
    )
    assert client.get(VICTIMS, {"incident_id": foreign_incident.pk}).status_code == 404
    assert client.get(first).json() == rows[0]
    contract("039", client.get(second).json())

    history_url = second + "observations/"
    assert write(client, history_url, note_payload(other.pk)).status_code == 404
    assert (
        write(
            client,
            history_url,
            note_payload(incident.pk) | {"observed_at": "2026-12-18T07:00:00"},
        ).status_code
        == 422
    )
    assert (
        client.post(
            history_url, note_payload(incident.pk), content_type="application/json"
        ).status_code
        == 403
    )
    assert (
        write(
            client,
            history_url,
            {"observed_at": "2026-12-18T07:00:00Z", "observation": "Synthetic"},
        ).status_code
        == 422
    )
    with patch(
        "apps.victim_management.events.record_audit", side_effect=AuditUnavailable
    ):
        assert write(client, history_url, note_payload(incident.pk)).status_code == 503
    assert not VictimObservation.objects.exists()
    notes = []
    for item in (
        "Synthetic observer noted an orange tag",
        "Synthetic observer noted a second tag",
    ):
        result = write(client, history_url, note_payload(incident.pk, item))
        assert result.status_code == 201
        notes.append(result.json())
        contract("040", notes[-1])
    assert notes[0]["observed_at"] == "2026-12-18T01:30:00+00:00"
    assert (
        notes[0]["observer_id"] == str(actor.pk)
        and notes[0]["victim_id"] == rows[1]["id"]
    )
    assert client.get(first + "observations/").json()["items"] == []
    history = client.get(history_url).json()
    contract("041", history)
    assert history["items"] == notes
    assert (
        AuditEvent.objects.filter(
            action="victim_observation_added", metadata={}
        ).count()
        == 2
    )
    assert OutboxEvent.objects.filter(event_type="VictimRecorded").count() == 2
    assert OutboxEvent.objects.filter(event_type="ObservationAdded").count() == 2
    assert Client().get(second).status_code == 401
    assert (
        client.get(
            second, headers={"X-Organization-ID": str(foreign_org.pk)}
        ).status_code
        == 404
    )
    Membership.objects.filter(org=org, user=actor).update(state="suspended")
    assert client.get(history_url).status_code == 404


def test_exact_responder_assignment_authorizes_only_its_incident(assignment_context):
    org, actor, dispatcher, responder, member, incident, decision = assignment_context
    other = Incident.objects.create(org=org, opened_by=actor)
    created = write(
        dispatcher, VICTIMS, {"incident_id": incident["id"], "alias": "SIM-A"}
    ).json()
    outside = write(
        dispatcher, VICTIMS, {"incident_id": str(other.pk), "alias": "SIM-B"}
    ).json()
    victim = f"{VICTIMS}{created['id']}/"
    assert responder.get(victim).status_code == 404
    resource = write(
        dispatcher, "/api/v1/resources/", {"code": "SIM-M09", "category": "synthetic"}
    ).json()
    assignment = write(
        dispatcher,
        "/api/v1/assignments/",
        {
            "resource_id": resource["id"],
            "decision_id": decision["id"],
            "responder_id": str(member.pk),
        },
    ).json()
    assignment_url = f"/api/v1/assignments/{assignment['id']}/"
    assert patch_state(dispatcher, assignment_url, "reserved", 1).status_code == 200
    assert responder.get(victim).status_code == 404
    assert patch_state(responder, assignment_url, "accepted", 2).status_code == 200
    assert responder.get(assignment_url).json()["incident_id"] == incident["id"]
    assert responder.get(victim).json() == created
    assert responder.get(VICTIMS, {"incident_id": incident["id"]}).json()["items"] == [
        created
    ]
    assert responder.get(f"{VICTIMS}{outside['id']}/").status_code == 404
    assert (
        write(
            responder, victim + "observations/", note_payload(incident["id"])
        ).status_code
        == 201
    )
    other_responder = User.objects.create_user(f"unassigned-{uuid4()}", PASSWORD)
    Membership.objects.create(
        org=org, user=other_responder, role="responder", state="active"
    )
    restricted = Client(enforce_csrf_checks=True)
    login(restricted, other_responder)
    assert restricted.get(victim).status_code == 404
    assert patch_state(responder, assignment_url, "active", 3).status_code == 200
    assert responder.get(victim).status_code == 200
    assert patch_state(responder, assignment_url, "completed", 4).status_code == 200
    assert responder.get(victim).status_code == 404
    assert consumer_obligations(
        "MessageDeliveryChanged", 1, "m09"
    ) == consumer_obligations("MessageDeliveryChanged", 1, "mvp")


def test_distinct_aliases_and_observation_history(case):
    org, dispatcher, _, _, _ = case
    first_incident = Incident.objects.create(org=org, opened_by=dispatcher)
    other_incident = Incident.objects.create(org=org, opened_by=dispatcher)
    first = Victim.objects.create(org=org, incident=first_incident, alias="SIM-01")
    second = Victim.objects.create(org=org, incident=first_incident, alias="SIM-02")
    assert (
        Victim.objects.create(org=org, incident=other_incident, alias=first.alias).pk
        != first.pk
    )
    with pytest.raises(IntegrityError), transaction.atomic():
        Victim.objects.create(org=org, incident=first_incident, alias=first.alias)
    with pytest.raises(IntegrityError), transaction.atomic():
        Victim.objects.create(org=org, incident=first_incident, alias="   ")
    observed = timezone.now()
    for index, text in enumerate(
        (
            "Synthetic observer noted an orange tag",
            "Synthetic observer noted a blue bag",
        )
    ):
        stamp = observed + timedelta(seconds=index)
        with patch("django.db.models.fields.timezone.now", return_value=stamp):
            VictimObservation.objects.create(
                org=org,
                victim=second,
                observer=dispatcher,
                observed_at=stamp,
                observation=text,
            )
    assert not VictimObservation.objects.filter(victim=first).exists()
    assert list(
        VictimObservation.objects.filter(victim=second)
        .order_by("created_at", "pk")
        .values_list("observation", flat=True)
    ) == [
        "Synthetic observer noted an orange tag",
        "Synthetic observer noted a blue bag",
    ]
    with pytest.raises(IntegrityError), transaction.atomic():
        VictimObservation.objects.create(
            org=org,
            victim=second,
            observer=dispatcher,
            observed_at=timezone.now(),
            observation="   ",
        )
