import base64
import json
import logging
from datetime import timedelta
from io import BytesIO
from random import Random
from unittest.mock import patch
from uuid import uuid4

import pytest
from django.db import DatabaseError
from django.test import Client
from PIL import Image, PngImagePlugin

from apps.identity.models import Membership, Organization, User
from apps.security_audit.models import AuditEvent
from apps.witness_reporting.models import Addendum, Attachment, Receipt, Report
from common.outbox.models import OutboxEvent

from .test_identity import CSRF, PASSWORD, login

pytestmark = pytest.mark.django_db
REPORTS = "/api/v1/reports/"
PROOF = "A" * 43
REPLACEMENT = "B" + "A" * 42


def send(client, path=REPORTS, values=None, proof=PROOF, replacement=None, secure=True):
    token = client.get(CSRF, secure=secure).json()["csrf_token"]
    headers = {"X-CSRFToken": token}
    if secure:
        headers["Referer"] = "https://testserver/"
    if proof is not None:
        headers["X-Receipt-Proof"] = proof
    if replacement is not None:
        headers["X-New-Receipt-Proof"] = replacement
    return client.post(
        path,
        values or {},
        content_type="application/json",
        headers=headers,
        secure=secure,
    )


@pytest.fixture
def intake():
    return Organization.objects.create(
        code="synthetic", display_name="Synthetic", intake=True
    )


@pytest.fixture
def payload():
    return {
        "client_uuid": str(uuid4()),
        "description": "Synthetic witness",
        "source": "unknown",
        "language": "ta",
        "location_note": "Location uncertain",
        "hazards": "Witness observed synthetic debris",
    }


def location(identifier, operation):
    return f"{REPORTS}{identifier}/{operation}/"


def test_report_replay_provenance_and_no_secret(intake, payload, caplog):
    logger = logging.getLogger("resqbridge.http")
    logger.addHandler(caplog.handler)
    client = Client(enforce_csrf_checks=True)
    try:
        first = send(client, values=payload)
        assert first.status_code == 201
        assert send(client, values=payload).json() == first.json()
        assert (
            send(client, values=payload | {"description": "changed"}).status_code == 409
        )
        assert send(client, values=payload, proof=REPLACEMENT).status_code == 404
    finally:
        logger.removeHandler(caplog.handler)
    assert first.json() == {
        "report_id": str(Report.objects.get().pk),
        "receipt_state": "server_received",
    }
    report = Report.objects.get()
    assert report.org_id == intake.pk and report.point is None
    assert (
        report.location_note == payload["location_note"]
        and report.hazards == payload["hazards"]
    )
    assert Receipt.objects.get().verifier != PROOF
    assert OutboxEvent.objects.filter(event_type="ReportReceived").count() == 1
    evidence = AuditEvent.objects.get()
    assert (
        evidence.metadata == {}
        and str(evidence.correlation_id) == first["X-Request-ID"]
    )
    assert PROOF not in caplog.text + first.content.decode() + json.dumps(
        evidence.metadata
    )


def test_invalid_input_tls_and_safe_error(intake, payload):
    client = Client(enforce_csrf_checks=True)
    assert send(client, values=payload | {"victim_estimate": -1}).status_code == 422
    assert send(client, values=payload | {"point": [181, 10]}).status_code == 422
    assert send(client, values=payload | {"accuracy_m": 10}).status_code == 422
    assert send(client, values=payload | {"org_id": str(intake.pk)}).status_code == 422
    assert send(client, values=payload, secure=False).status_code == 400
    assert not Report.objects.exists()
    result = send(
        client,
        values=payload
        | {
            "victim_estimate": 0,
            "point": [80, 13],
            "source": "manual",
            "accuracy_m": 25,
        },
    )
    assert result.status_code == 201
    assert Report.objects.get().point.startswith("POINT")


def test_receipt_rotation_expiry_and_corrections(intake, payload):
    client = Client(enforce_csrf_checks=True)
    result = send(client, values=payload)
    identifier = result.json()["report_id"]
    access = location(identifier, "receipt/access")
    rotate = location(identifier, "receipt/rotate")
    addenda = location(identifier, "addenda")
    old = Receipt.objects.get()
    assert timedelta(hours=23) < old.expires_at - old.created_at <= timedelta(hours=24)
    assert send(client, access, proof=None).status_code == 404
    assert send(client, access).status_code == 200
    correction = {
        "operation_id": str(uuid4()),
        "correction": "Updated synthetic witness statement",
    }
    addendum = send(client, addenda, values=correction)
    assert addendum.status_code == 201
    assert send(client, addenda, values=correction).json() == addendum.json()
    assert (
        send(client, addenda, values=correction | {"correction": "changed"}).status_code
        == 409
    )
    assert Receipt.objects.get().expires_at == old.expires_at
    assert Addendum.objects.get().receipt_id == old.pk
    assert Report.objects.get().description == payload["description"]
    assert send(client, rotate, replacement=REPLACEMENT).status_code == 201
    assert send(client, access).status_code == 404
    assert send(client, access, proof=REPLACEMENT).status_code == 200
    assert send(client, rotate, proof=REPLACEMENT, replacement=PROOF).status_code == 409
    active = Receipt.objects.get(revoked_at=None)
    assert active.expires_at == old.expires_at
    Receipt.objects.filter(pk=active.pk).update(
        expires_at=active.created_at + timedelta(seconds=1)
    )
    with patch(
        "apps.witness_reporting.services.timezone.now",
        return_value=active.created_at + timedelta(seconds=2),
    ):
        assert send(client, access, proof=REPLACEMENT).status_code == 404
        assert (
            send(client, addenda, values=correction, proof=REPLACEMENT).status_code
            == 404
        )
    assert Addendum.objects.count() == 1


def test_wrong_proof_and_wrong_owner(intake, payload):
    client = Client(enforce_csrf_checks=True)
    first = send(client, values=payload).json()["report_id"]
    second = send(
        client, values=payload | {"client_uuid": str(uuid4())}, proof=REPLACEMENT
    ).json()["report_id"]
    assert first != second
    assert send(client, location(second, "receipt/access")).status_code == 404
    assert (
        send(
            client,
            location(second, "addenda"),
            values={"operation_id": str(uuid4()), "correction": "Not allowed"},
        ).status_code
        == 404
    )

    other = Organization.objects.create(code="other", display_name="Other")
    owner = User.objects.create_user("owner", PASSWORD)
    stranger = User.objects.create_user("stranger", PASSWORD)
    for user in (owner, stranger):
        Membership.objects.create(org=other, user=user, role="reporter", state="active")
    owner_client, stranger_client = (
        Client(enforce_csrf_checks=True),
        Client(enforce_csrf_checks=True),
    )
    login(owner_client, owner)
    login(stranger_client, stranger)
    owned = send(owner_client, values=payload, proof=None)
    assert owned.status_code == 201
    own_id = owned.json()["report_id"]
    assert (
        send(owner_client, location(own_id, "receipt/access"), proof=None).status_code
        == 200
    )
    assert (
        send(
            stranger_client, location(own_id, "receipt/access"), proof=None
        ).status_code
        == 404
    )
    assert not Addendum.objects.exists()


def test_mandatory_audit_failure_rolls_back(intake, payload):
    with patch(
        "apps.security_audit.services.AuditEvent.objects.get_or_create",
        side_effect=DatabaseError("fixture"),
    ):
        response = send(Client(enforce_csrf_checks=True), values=payload)
    assert response.status_code == 503
    assert b"fixture" not in response.content
    assert (
        not Report.objects.exists()
        and not Receipt.objects.exists()
        and not OutboxEvent.objects.exists()
    )


def test_attachment_validation_and_scope(intake, payload, settings, tmp_path):
    settings.ATTACHMENT_ROOT = tmp_path
    owner = User.objects.create_user("image-owner", PASSWORD)
    stranger = User.objects.create_user("image-stranger", PASSWORD)
    other = Organization.objects.create(code="image-other", display_name="Other")
    Membership.objects.create(org=intake, user=owner, role="reporter", state="active")
    Membership.objects.create(org=other, user=stranger, role="reporter", state="active")
    client = Client(enforce_csrf_checks=True)
    outsider = Client(enforce_csrf_checks=True)
    login(client, owner)
    login(outsider, stranger)
    first = send(client, values=payload, proof=None).json()["report_id"]
    second = send(client, values=payload | {"client_uuid": str(uuid4())}, proof=None)
    url = location(first, "attachments")
    metadata = PngImagePlugin.PngInfo()
    metadata.add_text("Comment", "private synthetic metadata")
    buffer = BytesIO()
    Image.new("RGB", (8, 8), "red").save(buffer, format="PNG", pnginfo=metadata)
    raw = buffer.getvalue()
    values = {"artifact": base64.b64encode(raw).decode(), "media_type": "image/png"}
    assert send(Client(), url, values, proof=PROOF).status_code == 401
    assert send(outsider, url, values, proof=None).status_code == 404
    assert client.post(url, values, content_type="application/json").status_code == 403
    assert (
        send(client, url, {"artifact": values["artifact"]}, proof=None).status_code
        == 422
    )
    assert (
        send(client, url, values | {"media_type": "image/gif"}, proof=None).status_code
        == 415
    )
    assert (
        send(client, url, values | {"media_type": "image/jpeg"}, proof=None).status_code
        == 415
    )
    assert (
        send(client, url, values | {"artifact": "%%%%"}, proof=None).status_code == 422
    )
    invalid = values | {"artifact": base64.b64encode(raw[:35]).decode()}
    assert send(client, url, invalid, proof=None).status_code == 422
    with BytesIO() as large:
        Image.new("1", (4001, 4000)).save(large, format="PNG")
        invalid = values | {"artifact": base64.b64encode(large.getvalue()).decode()}
    assert send(client, url, invalid, proof=None).status_code == 413
    with patch(
        "apps.security_audit.services.AuditEvent.objects.get_or_create",
        side_effect=DatabaseError("fixture"),
    ):
        assert send(client, url, values, proof=None).status_code == 503
    assert not Attachment.objects.exists()
    assert not list(tmp_path.iterdir())
    response = send(client, url, values, proof=None)
    assert response.status_code == 201
    assert set(response.json()) == {"id", "created_at"}
    assert send(client, url, values, proof=None).json() == response.json()
    attachment = Attachment.objects.get(report_id=first)
    assert not Attachment.objects.filter(report_id=second.json()["report_id"]).exists()
    stored = tmp_path / attachment.storage_key
    assert stored.stat().st_size == attachment.byte_count
    assert b"private synthetic metadata" not in stored.read_bytes()
    with Image.open(stored) as image:
        assert image.getpixel((0, 0)) == (255, 0, 0, 255)
        assert not image.info
    evidence = AuditEvent.objects.get(action="report_attachment")
    assert evidence.metadata == {} and evidence.target_id == attachment.pk


def test_attachment_jpeg_and_route_body_limit(intake, payload, settings, tmp_path):
    settings.ATTACHMENT_ROOT = tmp_path
    owner = User.objects.create_user("jpeg-owner", PASSWORD)
    Membership.objects.create(org=intake, user=owner, role="reporter", state="active")
    client = Client(enforce_csrf_checks=True)
    login(client, owner)
    report = send(client, values=payload, proof=None).json()["report_id"]
    url = location(report, "attachments")
    pixels = Random(1234).randbytes(512 * 512 * 3)
    with BytesIO() as buffer:
        exif = Image.Exif()
        exif[270] = "private synthetic metadata"
        Image.frombytes("RGB", (512, 512), pixels).save(
            buffer, format="JPEG", quality=90, exif=exif
        )
        raw = buffer.getvalue()
    assert len(raw) > settings.API_REQUEST_BODY_LIMIT
    values = {"artifact": base64.b64encode(raw).decode(), "media_type": "image/jpeg"}
    assert send(client, url, values, proof=None).status_code == 201
    attachment = Attachment.objects.get(report_id=report)
    with Image.open(tmp_path / attachment.storage_key) as image:
        assert image.format == "JPEG" and image.size == (512, 512)
        assert not image.getexif()
    encoded = base64.b64encode(b"x" * (1024 * 1024 + 1)).decode()
    assert (
        send(client, url, values | {"artifact": encoded}, proof=None).status_code == 413
    )
    assert (
        send(
            client, values=payload | {"description": "x" * 65536}, proof=None
        ).status_code
        == 413
    )
    assert Attachment.objects.count() == 1
