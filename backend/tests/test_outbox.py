from uuid import uuid4

import pytest
from django.db import transaction

from common.outbox.models import ConsumerReceipt, OutboxEvent
from common.outbox.services import (
    append_outbox,
    apply_consumer,
    claim_next,
    fail,
    replay_failed,
)

pytestmark = pytest.mark.django_db(transaction=True)


def sample():
    aggregate = uuid4()
    return {
        "event_type": "MessageDeliveryChanged",
        "schema_version": 1,
        "aggregate_type": "messages",
        "aggregate_id": aggregate,
        "correlation_id": uuid4(),
        "scope_org": uuid4(),
        "payload": {"message_id": str(aggregate), "delivery_state": "delivered"},
    }


def create():
    with transaction.atomic():
        return append_outbox(**sample())


def test_outbox_rollback():
    with pytest.raises(RuntimeError, match="fixture abort"):
        with transaction.atomic():
            append_outbox(**sample())
            raise RuntimeError("fixture abort")
    assert not OutboxEvent.objects.exists()


def test_rejects_unauthorized_consumer_without_effect():
    event = create()
    leased = claim_next()
    assert leased.id == event.id

    def forbidden_effect(_):
        pytest.fail("Unauthorized callback ran")

    with pytest.raises(PermissionError):
        apply_consumer(event.id, leased.version, "M17", forbidden_effect)
    assert not ConsumerReceipt.objects.exists()


def test_failed_effect_rolls_back_then_replay_preserves_identity():
    event = create()
    claimed = claim_next()

    def broken(effect_event):
        OutboxEvent.objects.filter(id=effect_event.id).update(failure_code="temporary")
        raise RuntimeError("synthetic consumer failure")

    with pytest.raises(RuntimeError):
        apply_consumer(event.id, claimed.version, "M15", broken)
    event.refresh_from_db()
    assert event.failure_code is None
    assert not ConsumerReceipt.objects.exists()
    fail(event.id, claimed.version, permanent=True)
    audited = []
    with pytest.raises(PermissionError):
        replay_failed(
            event.id,
            scope_org=event.scope_org,
            authorize=lambda _: False,
            audit=lambda *args: audited.append(args),
            reason_code="contract_repaired",
        )
    assert not audited
    replay_failed(
        event.id,
        scope_org=event.scope_org,
        authorize=lambda _: True,
        audit=lambda *args: audited.append(args),
        reason_code="contract_repaired",
    )
    event.refresh_from_db()
    assert event.state == "retry"
    assert audited == [(event.id, event.correlation_id, "contract_repaired")]
    claimed = claim_next()
    assert apply_consumer(event.id, claimed.version, "M15", lambda _: None)
    assert not apply_consumer(event.id, claimed.version, "M15", lambda _: None)


@pytest.mark.parametrize("profile", ["mvp", "stage3"])
def test_profile_transitions_keep_event_obligations(settings, profile):
    from common.outbox.dispatcher import dispatch_one

    full = create()
    settings.OUTBOX_RELEASE_PROFILE = profile
    deferred = create()
    assert full.required_consumers == ["M15"]
    assert deferred.required_consumers == []

    assert dispatch_one({})
    full.refresh_from_db()
    assert full.state == "retry"
    assert not ConsumerReceipt.objects.exists()

    settings.OUTBOX_RELEASE_PROFILE = "full"
    delivered = []
    with pytest.raises(ValueError, match="Missing enabled"):
        dispatch_one({})
    with pytest.raises(ValueError, match="Invalid outbox consumer"):
        dispatch_one({"M15": delivered.append, "other": delivered.append})
    settings.OUTBOX_RELEASE_PROFILE = "unknown"
    with pytest.raises(ValueError, match="Unsupported"):
        dispatch_one({})
    settings.OUTBOX_RELEASE_PROFILE = "full"
    assert dispatch_one({"M15": delivered.append})
    deferred.refresh_from_db()
    assert deferred.state == "done"
    assert delivered == []
    assert not ConsumerReceipt.objects.exists()

    OutboxEvent.objects.filter(pk=full.pk).update(next_at=None)
    assert dispatch_one({"M15": delivered.append})
    full.refresh_from_db()
    assert full.state == "done"
    assert [row.pk for row in delivered] == [full.pk]
    assert ConsumerReceipt.objects.get().consumer == "M15"


def test_mandatory_failure_exhausts_without_receipt():
    from common.outbox.dispatcher import dispatch_one

    def broken(_):
        raise RuntimeError("fixture failure")

    event = create()
    for _ in range(5):
        assert dispatch_one({"M15": broken})
        OutboxEvent.objects.filter(pk=event.pk).update(next_at=None)
    event.refresh_from_db()
    assert event.state == "failed"
    assert event.attempts == 5
    assert event.completed_at is None
    assert not ConsumerReceipt.objects.exists()
