import json
from unittest.mock import patch
from uuid import uuid4

import pytest
from django.db import DatabaseError
from django.test import Client

from apps.identity.models import Membership, Organization, User
from apps.location_resolution.models import Observation, Resolution
from apps.location_resolution.selectors import select_resolution
from apps.security_audit.models import AuditEvent
from apps.witness_reporting.models import Report
from common.outbox.models import OutboxEvent

from .test_identity import PASSWORD, login
from .test_witness_reporting import send

pytestmark = pytest.mark.django_db
OBS = "/api/v1/location-observations/"


@pytest.fixture
def location_case():
    org = Organization.objects.create(
        code="location", display_name="Location", intake=True
    )
    dispatcher = User.objects.create_user("dispatcher", PASSWORD)
    Membership.objects.create(
        org=org, user=dispatcher, role="dispatcher", state="active"
    )
    client = Client(enforce_csrf_checks=True)
    login(client, dispatcher)
    report = send(
        Client(enforce_csrf_checks=True),
        values={
            "client_uuid": str(uuid4()),
            "description": "Synthetic report",
            "language": "en",
            "source": "device",
            "point": [80.25, 13.05],
            "accuracy_m": 23,
            "location_note": "Possible road junction",
            "observed_at": "2026-12-18T00:00:00Z",
        },
    )
    assert report.status_code == 201
    return org, dispatcher, client, report.json()["report_id"]


def write(client, payload, url=OBS):
    return send(client, url, values=payload, proof=None)


@pytest.mark.parametrize(
    ("fields", "expected"),
    [
        ({"point": [181, 0]}, 422),
        ({"point": [0, -91]}, 422),
        ({"point": [float("nan"), 0]}, 422),
        ({"point": [0, 0], "accuracy_m": -0.01}, 422),
        ({"point": [0, 0], "accuracy_m": 99999999.99}, 201),
        ({"point": [0, 0], "accuracy_m": 100000000}, 422),
        ({"point": [0, 0], "accuracy_m": 0.001}, 422),
        ({"accuracy_m": 1}, 422),
        ({"source": "unavailable"}, 201),
    ],
)
def test_location_validation(location_case, fields, expected):
    _, _, client, report_id = location_case
    response = write(client, {"report_id": report_id, "source": "manual"} | fields)
    assert response.status_code == expected
    if expected == 201:
        row = client.get(f"{OBS}{response.json()['id']}/", secure=True).json()
        assert row["normalized"]["point"] == fields.get("point")
        assert row["normalized"]["accuracy_m"] == fields.get("accuracy_m")
    else:
        assert not Observation.objects.exists()


def test_provenance_reload_and_isolation(location_case):
    org, dispatcher, client, report_id = location_case
    original = {"report_id": report_id, "source": "report"}
    created = write(client, original)
    assert created.status_code == 201
    assert created.json() == write(client, original).json()
    url = f"{OBS}{created.json()['id']}/"
    assert (
        client.post(
            url + "resolutions/",
            {"rationale": "Blocked"},
            content_type="application/json",
            secure=True,
        ).status_code
        == 403
    )
    invalid = write(
        client,
        {"point": [1, 1], "accuracy_m": 100000000, "rationale": "Overflow"},
        url + "resolutions/",
    )
    assert invalid.status_code == 422
    reviewed = write(
        client,
        {
            "point": [80.5, 13.25],
            "accuracy_m": 12.34,
            "rationale": "Synthetic correction",
        },
        url + "resolutions/",
    )
    assert reviewed.status_code == 201
    with patch(
        "apps.security_audit.services.AuditEvent.objects.get_or_create",
        side_effect=DatabaseError("fixture"),
    ):
        failed_review = write(
            client, {"rationale": "Rolled back"}, url + "resolutions/"
        )
    assert failed_review.status_code == 503
    assert Resolution.objects.count() == 1
    assert client.get(url, secure=True).json()["reviewed"] == reviewed.json()
    second = write(
        client, {"rationale": "Position now uncertain"}, url + "resolutions/"
    )
    assert second.status_code == 201
    assert Resolution.objects.count() == 2
    result = client.get(url, secure=True)
    assert result["Cache-Control"] == "no-store"
    reloaded = result.json()
    assert (
        reloaded["original"]
        == reloaded["normalized"]
        == {
            "point": [80.25, 13.05],
            "source": "device",
            "accuracy_m": 23.0,
            "note": "Possible road junction",
        }
    )
    assert reloaded["reviewed"] == second.json()
    assert (
        reloaded["reviewed"]["point"] is None and reloaded["reviewed"]["revision"] == 2
    )
    assert reloaded["reviewed"]["report_id"] == report_id
    prior = select_resolution(dispatcher, org.pk, reviewed.json()["id"])
    assert prior == reviewed.json()
    assert prior["source"] == "manual" and prior["accuracy_m"] == 12.34
    assert Report.objects.get().point == "POINT(80.25 13.05)"
    assert OutboxEvent.objects.filter(event_type="LocationObserved").count() == 1
    assert OutboxEvent.objects.filter(event_type="LocationReviewed").count() == 2
    assert list(
        AuditEvent.objects.filter(action="location_reviewed").values_list(
            "metadata", flat=True
        )
    ) == [{}, {}]

    other = Organization.objects.create(code="unrelated", display_name="Unrelated")
    actor = User.objects.create_user("foreign-dispatcher", PASSWORD)
    Membership.objects.create(org=other, user=actor, role="dispatcher", state="active")
    outsider = Client(enforce_csrf_checks=True)
    login(outsider, actor)
    assert write(outsider, original).status_code == 404
    assert outsider.get(url, secure=True).status_code == 404
    assert (
        write(outsider, {"rationale": "Unauthorized"}, url + "resolutions/").status_code
        == 404
    )
    assert select_resolution(actor, other.pk, reviewed.json()["id"]) is None
    assert select_resolution(actor, org.pk, reviewed.json()["id"]) is None
    Membership.objects.create(org=org, user=actor, role="reporter", state="active")
    assert (
        outsider.get(
            url, secure=True, headers={"X-Organization-ID": str(org.pk)}
        ).status_code
        == 403
    )
    Membership.objects.filter(org=org, user=dispatcher).update(state="suspended")
    assert client.get(url, secure=True).status_code == 403
    assert Resolution.objects.count() == 2


def test_location_exact_precision_and_transaction(location_case):
    _, _, client, report_id = location_case
    token = client.get("/api/v1/auth/csrf/", secure=True).json()["csrf_token"]
    raw = json.dumps(
        {
            "report_id": report_id,
            "source": "manual",
            "point": [1, 1],
            "accuracy_m": "decimal",
        }
    )
    invalid = client.post(
        OBS,
        raw.replace('"decimal"', "99999999.990000001"),
        content_type="application/json",
        secure=True,
        headers={"X-CSRFToken": token, "Referer": "https://testserver/"},
    )
    assert invalid.status_code == 422
    with patch(
        "apps.security_audit.services.AuditEvent.objects.get_or_create",
        side_effect=DatabaseError("fixture"),
    ):
        assert (
            write(client, {"report_id": report_id, "source": "report"}).status_code
            == 503
        )
    assert not Observation.objects.exists()
    assert not OutboxEvent.objects.filter(event_type="LocationObserved").exists()
