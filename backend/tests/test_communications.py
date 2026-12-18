from unittest.mock import patch
from uuid import uuid4

import pytest
from django.test import Client

from apps.communications.models import DeliveryAttempt, Message, MessageAcknowledgement
from apps.communications.services import process_attempt
from apps.identity.models import Membership, Organization, User
from apps.security_audit.models import AuditEvent
from common.audit import AuditUnavailable
from common.outbox.dispatcher import dispatch_one
from common.outbox.models import ConsumerReceipt, OutboxEvent

from .test_identity import PASSWORD, login
from .test_incident_reconciliation import BASE, write
from .test_incident_reconciliation import case as case

pytestmark = pytest.mark.django_db
MESSAGES = "/api/v1/messages/"


@pytest.fixture
def communication(case, settings):
    settings.OUTBOX_RELEASE_PROFILE = "mvp"
    org, actor, sender, _, resolution = case
    incident = write(sender, BASE, {"resolution_id": resolution}).json()
    incident_url = f"{BASE}{incident['id']}/"
    reviewed = write(
        sender, incident_url, {"state": "under_review"}, method="patch", version=1
    ).json()
    decision = write(
        sender,
        incident_url + "decisions/",
        {
            "decision": "Review incident",
            "rationale": "Synthetic",
            "operation_id": str(uuid4()),
        },
        version=reviewed["version"],
    ).json()
    recipient = User.objects.create_user("recipient", PASSWORD)
    membership = Membership.objects.create(
        org=org, user=recipient, role="reporter", state="active"
    )
    receiver = Client(enforce_csrf_checks=True)
    login(receiver, recipient)
    return (
        sender,
        receiver,
        membership,
        {
            "incident_id": incident["id"],
            "decision_id": decision["id"],
            "recipient_id": str(membership.pk),
            "template": "incident_review",
        },
    )


def test_synthetic_delivery_and_acknowledgement(communication):
    sender, receiver, membership, body = communication
    assert (
        receiver.post(
            MESSAGES, body, content_type="application/json", secure=True
        ).status_code
        == 403
    )
    assert write(receiver, MESSAGES, body).status_code == 403
    assert write(sender, MESSAGES, body | {"template": "email"}).status_code == 422
    assert (
        write(sender, MESSAGES, body | {"decision_id": str(uuid4())}).status_code == 404
    )
    assert (
        write(sender, MESSAGES, body | {"recipient_id": str(uuid4())}).status_code
        == 404
    )
    with patch(
        "apps.communications.services.record_audit", side_effect=AuditUnavailable
    ):
        assert write(sender, MESSAGES, body).status_code == 503
    assert not Message.objects.exists()
    assert not OutboxEvent.objects.filter(event_type="MessageDeliveryChanged").exists()
    queued = write(sender, MESSAGES, body)
    assert queued.status_code == 201
    assert write(sender, MESSAGES, body).json() == queued.json()
    assert Message.objects.count() == 1
    identifier = queued.json()["id"]
    url = f"{MESSAGES}{identifier}/"
    attempts = url + "attempts/"
    ack = url + "acknowledge/"
    assert receiver.get(attempts, secure=True).json()["state"] == "queued"
    assert Client().get(attempts, secure=True).status_code == 401
    assert write(sender, ack, {}, version=1).status_code == 404
    assert write(receiver, ack, {}, version=1).status_code == 409
    assert process_attempt()
    assert receiver.get(attempts, secure=True).json()["state"] == "sent"
    assert process_attempt(failure_id=Message.objects.get().pk)
    failed = sender.get(attempts, secure=True)
    assert failed.json()["state"] == "failed"
    assert failed.json()["retry_available"] is True
    assert failed.json()["items"][0]["error_code"] == "mock_failure"
    assert failed["ETag"] == '"3"'
    assert write(sender, url + "retry/", {}, version=2).status_code == 412
    assert write(sender, url + "retry/", {}, version=3).json()["state"] == "queued"
    assert write(sender, url + "retry/", {}, version=3).json()["state"] == "queued"
    assert process_attempt()
    assert process_attempt()
    delivered = receiver.get(attempts, secure=True).json()
    assert delivered["state"] == "delivered"
    assert [row["outcome"] for row in delivered["items"]] == ["failed", "delivered"]
    assert delivered["acknowledged_at"] is None
    assert write(receiver, ack, {}, version=6).json()["state"] == "acknowledged"
    assert write(receiver, ack, {}, version=6).json()["state"] == "acknowledged"
    assert sender.get(attempts, secure=True).json()["acknowledged_at"]
    assert MessageAcknowledgement.objects.get().actor_id == membership.user_id
    assert AuditEvent.objects.filter(action="message_acknowledged").count() == 1
    assert OutboxEvent.objects.filter(event_type="MessageAcknowledged").count() == 1
    assert list(
        OutboxEvent.objects.filter(event_type="MessageDeliveryChanged")
        .order_by("created_at")
        .values_list("payload__delivery_state", flat=True)
    ) == [
        "queued",
        "sent",
        "failed",
        "queued",
        "sent",
        "delivered",
        "acknowledged",
    ]
    while dispatch_one({}):
        pass
    assert not ConsumerReceipt.objects.exists()


def test_scope_and_retry_exhaustion(communication):
    sender, receiver, membership, body = communication
    foreign = Organization.objects.create(code="foreign", display_name="Other")
    outsider = User.objects.create_user("outsider", PASSWORD)
    foreign_recipient = Membership.objects.create(
        org=foreign, user=outsider, role="dispatcher", state="active"
    )
    outsider_client = Client(enforce_csrf_checks=True)
    login(outsider_client, outsider)
    assert (
        write(
            sender, MESSAGES, body | {"recipient_id": str(foreign_recipient.pk)}
        ).status_code
        == 404
    )
    message = write(sender, MESSAGES, body).json()
    row = Message.objects.get(pk=message["id"])
    url = f"{MESSAGES}{row.pk}/"
    assert outsider_client.get(url + "attempts/", secure=True).status_code == 404
    assert (
        write(outsider_client, url + "acknowledge/", {}, version=1).status_code == 404
    )
    for index in range(3):
        assert process_attempt()
        assert process_attempt(failure_id=row.pk)
        row.refresh_from_db()
        if index < 2:
            assert (
                write(sender, url + "retry/", {}, version=row.version).status_code
                == 200
            )
    assert DeliveryAttempt.objects.count() == 3
    exhausted = sender.get(url + "attempts/", secure=True).json()
    assert exhausted["state"] == "failed" and not exhausted["retry_available"]
    assert write(sender, url + "retry/", {}, version=row.version).status_code == 409
    assert (
        write(receiver, url + "acknowledge/", {}, version=row.version).status_code
        == 409
    )
    Membership.objects.filter(pk=membership.pk).update(state="suspended")
    assert receiver.get(url + "attempts/", secure=True).status_code == 404
    assert not MessageAcknowledgement.objects.exists()
