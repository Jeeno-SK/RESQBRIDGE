from uuid import uuid4

import pytest
from django.test import Client, override_settings

from apps.identity.models import Membership, User
from apps.offline_sync.models import IdempotencyRecord
from apps.security_audit.models import AuditEvent
from apps.witness_reporting.models import Report
from common.outbox.models import OutboxEvent
from common.outbox.profiles import consumer_obligations

from .test_identity import CSRF, PASSWORD, login
from .test_witness_reporting import PROOF, REPLACEMENT, REPORTS, intake, payload  # noqa: F401

pytestmark = [pytest.mark.django_db, pytest.mark.usefixtures("intake")]


def post(client, data, principal="anonymous", proof=PROOF, org=None):
    headers = {
        "X-CSRFToken": client.get(CSRF, secure=True).json()["csrf_token"],
        "Referer": "https://testserver/",
        "X-Report-Replay-Principal": principal,
    }
    if proof:
        headers["X-Receipt-Proof"] = proof
    if org:
        headers["X-Organization-ID"] = str(org.pk)
    return client.post(
        REPORTS, data, content_type="application/json", secure=True, headers=headers
    )


@override_settings(OUTBOX_RELEASE_PROFILE="m05")
def test_committed_response_loss_and_replay_protection(payload):  # noqa: F811
    client = Client(enforce_csrf_checks=True)
    first = post(client, payload)
    assert first.status_code == 201
    assert post(client, payload).json() == first.json()
    assert post(client, payload, proof=None).status_code == 401
    assert post(client, payload, proof=REPLACEMENT).status_code == 404
    assert post(client, payload | {"description": "Changed"}).status_code == 409
    assert Report.objects.count() == IdempotencyRecord.objects.count() == 1
    record = IdempotencyRecord.objects.get()
    assert record.state == "complete" and record.version == 2
    assert str(record.result_id) == first.json()["report_id"]
    assert (
        PROOF
        not in record.principal_digest + record.fingerprint + first.content.decode()
    )
    assert OutboxEvent.objects.filter(event_type="ReportReceived").count() == 1
    assert AuditEvent.objects.filter(action="report_received").count() == 1


@override_settings(OUTBOX_RELEASE_PROFILE="m05")
def test_server_binds_replay_to_live_account_and_organization(intake, payload):  # noqa: F811
    client = Client(enforce_csrf_checks=True)
    reporter = User.objects.create_user("offline-reporter", PASSWORD)
    Membership.objects.create(
        org=intake, user=reporter, role="reporter", state="active"
    )
    assert (
        post(
            client, payload, principal=str(reporter.pk), proof=None, org=intake
        ).status_code
        == 401
    )
    assert login(client, reporter).status_code == 200
    assert (
        post(
            client, payload, principal=str(uuid4()), proof=None, org=intake
        ).status_code
        == 401
    )
    assert post(client, payload).status_code == 401
    assert (
        post(client, payload, principal=str(reporter.pk), proof=None).status_code == 403
    )
    assert not Report.objects.exists()
    assert (
        post(
            client, payload, principal=str(reporter.pk), proof=None, org=intake
        ).status_code
        == 201
    )


@override_settings(OUTBOX_RELEASE_PROFILE="mvp")
def test_mvp_profile_unchanged(payload):  # noqa: F811
    assert post(Client(), payload).status_code == 400
    assert not Report.objects.exists()
    assert consumer_obligations(
        "MessageDeliveryChanged", 1, "m05"
    ) == consumer_obligations("MessageDeliveryChanged", 1, "mvp")
    assert "M15" in consumer_obligations("MessageDeliveryChanged", 1, "full")
