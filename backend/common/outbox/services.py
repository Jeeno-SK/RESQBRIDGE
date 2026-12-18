from datetime import timedelta
from uuid import UUID

from django.conf import settings
from django.db import connection, transaction
from django.db.models import Q
from django.utils import timezone

from .models import ConsumerReceipt, OutboxEvent
from .profiles import consumer_obligations


def append_outbox(
    *,
    event_type,
    schema_version,
    aggregate_type,
    aggregate_id,
    correlation_id,
    payload,
    scope_org=None,
):
    if not connection.in_atomic_block:
        raise RuntimeError("Append the event inside its owning transaction.")
    if not isinstance(payload, dict):
        raise ValueError("Event payload must be an object.")
    # Catalog entries define the allowed fields, scope, and producer aggregate.
    from .catalog import validate_event

    validate_event(
        event_type, schema_version, aggregate_type, aggregate_id, scope_org, payload
    )
    return OutboxEvent.objects.create(
        event_type=event_type,
        schema_version=schema_version,
        aggregate_type=aggregate_type,
        aggregate_id=aggregate_id,
        correlation_id=UUID(str(correlation_id)),
        payload=payload,
        required_consumers=consumer_obligations(
            event_type, schema_version, settings.OUTBOX_RELEASE_PROFILE
        ),
        scope_org=scope_org,
    )


@transaction.atomic
def claim_next(*, lease_seconds=30, max_attempts=5):
    now = timezone.now()
    ready = Q(state__in=["pending", "retry"]) & (Q(next_at__lte=now) | Q(next_at=None))
    expired = Q(state="leased", lease_until__lte=now)
    candidates = OutboxEvent.objects.select_for_update(skip_locked=True).filter(
        ready | expired
    )
    candidates.filter(attempts__gte=max_attempts).update(
        state="failed",
        failure_code="retry_exhausted",
        lease_until=None,
    )
    event = (
        candidates.filter(attempts__lt=max_attempts)
        .order_by("created_at", "id")
        .first()
    )
    if event is None:
        return None
    event.state = "leased"
    event.attempts += 1
    event.version += 1
    event.lease_until = now + timedelta(seconds=lease_seconds)
    event.save(update_fields=["state", "attempts", "version", "lease_until"])
    return event


def _locked_lease(event_id, version):
    return OutboxEvent.objects.select_for_update().get(
        id=event_id, version=version, state="leased", lease_until__gt=timezone.now()
    )


@transaction.atomic
def apply_consumer(event_id, version, consumer, effect):
    from .catalog import event_contract

    event = _locked_lease(event_id, version)
    contract = event_contract(event.event_type, event.schema_version)
    if (
        consumer not in event.required_consumers
        or consumer not in contract["authorizedConsumers"]
    ):
        raise PermissionError("Consumer is not authorized for this event.")
    if ConsumerReceipt.objects.filter(event=event, consumer=consumer).exists():
        return False
    # The effect must use the same database transaction and no external I/O.
    effect(event)
    ConsumerReceipt.objects.create(event=event, consumer=consumer)
    return True


@transaction.atomic
def finish(event_id, version):
    from .catalog import event_contract

    event = _locked_lease(event_id, version)
    required = set(event.required_consumers)
    if not required <= set(
        event_contract(event.event_type, event.schema_version)["authorizedConsumers"]
    ):
        raise ValueError("Invalid stored consumer obligations.")
    recorded = set(event.consumerreceipt_set.values_list("consumer", flat=True))
    if not required <= recorded:
        raise RuntimeError("Required consumer effects are incomplete.")
    event.state = "done"
    event.completed_at = timezone.now()
    event.lease_until = None
    event.next_at = None
    event.failure_code = None
    event.save(
        update_fields=[
            "state",
            "completed_at",
            "lease_until",
            "next_at",
            "failure_code",
        ]
    )


@transaction.atomic
def fail(event_id, version, *, permanent=False, max_attempts=5):
    event = _locked_lease(event_id, version)
    exhausted = event.attempts >= max_attempts
    event.state = "failed" if permanent or exhausted else "retry"
    event.failure_code = "unsupported_event" if permanent else "consumer_failed"
    event.next_at = (
        timezone.now() + timedelta(seconds=min(2 ** min(event.attempts, 8), 300))
        if event.state == "retry"
        else None
    )
    event.lease_until = None
    event.save(update_fields=["state", "failure_code", "next_at", "lease_until"])


@transaction.atomic
def replay_failed(event_id, *, scope_org, authorize, audit, reason_code):
    from .catalog import event_contract

    if reason_code not in {"dependency_recovered", "contract_repaired"}:
        raise ValueError("Invalid replay reason.")
    event = OutboxEvent.objects.select_for_update().get(
        id=event_id, scope_org=scope_org, state="failed"
    )
    if not authorize(event):
        raise PermissionError("Replay is not authorized.")
    event_contract(event.event_type, event.schema_version)
    audit(event.id, event.correlation_id, reason_code)
    event.state = "retry"
    event.attempts = 0
    event.next_at = timezone.now()
    event.failure_code = None
    event.version += 1
    event.save(
        update_fields=["state", "attempts", "next_at", "failure_code", "version"]
    )
