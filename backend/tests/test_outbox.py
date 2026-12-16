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
