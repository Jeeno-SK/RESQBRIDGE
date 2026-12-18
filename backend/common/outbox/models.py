import uuid

from django.db import models
from django.db.models import Q
from django.db.models.functions import Length, Trim

models.CharField.register_lookup(Length)
models.CharField.register_lookup(Trim)


class OutboxEvent(models.Model):
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    created_at = models.DateTimeField(auto_now_add=True)
    event_type = models.CharField(max_length=120)
    schema_version = models.PositiveIntegerField()
    aggregate_type = models.CharField(max_length=120)
    aggregate_id = models.UUIDField()
    scope_org = models.UUIDField(null=True)
    correlation_id = models.UUIDField()
    payload = models.JSONField()
    required_consumers = models.JSONField(default=list, editable=False)
    attempts = models.PositiveIntegerField(default=0)
    next_at = models.DateTimeField(null=True)
    lease_until = models.DateTimeField(null=True)
    completed_at = models.DateTimeField(null=True)
    failure_code = models.CharField(max_length=120, null=True)
    state = models.CharField(max_length=120, default="pending")
    version = models.PositiveIntegerField(default=1)

    class Meta:
        db_table = "outbox_events"
        constraints = [
            models.CheckConstraint(
                condition=Q(event_type__trim__length__gt=0),
                name="outbox_event_type_nonempty",
            ),
            models.CheckConstraint(
                condition=Q(aggregate_type__trim__length__gt=0),
                name="outbox_aggregate_type_nonempty",
            ),
            models.CheckConstraint(
                condition=Q(failure_code__trim__length__gt=0)
                | Q(failure_code__isnull=True),
                name="outbox_failure_nonempty",
            ),
            models.CheckConstraint(
                condition=Q(schema_version__gt=0, version__gt=0),
                name="outbox_positive_versions",
            ),
            models.CheckConstraint(
                condition=Q(state__in=["pending", "leased", "done", "retry", "failed"]),
                name="outbox_known_state",
            ),
            models.CheckConstraint(
                condition=Q(state="done", completed_at__isnull=False)
                | (~Q(state="done") & Q(completed_at__isnull=True)),
                name="outbox_done_timestamp",
            ),
        ]
        indexes = [
            models.Index(
                fields=["next_at", "created_at"],
                condition=Q(state__in=["pending", "retry"]),
                name="outbox_due_idx",
            ),
            models.Index(
                fields=["lease_until"],
                condition=Q(state="leased"),
                name="outbox_lease_idx",
            ),
        ]


class ConsumerReceipt(models.Model):
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    created_at = models.DateTimeField(auto_now_add=True)
    event = models.ForeignKey(OutboxEvent, on_delete=models.PROTECT, db_index=False)
    consumer = models.CharField(max_length=120)

    class Meta:
        db_table = "consumer_receipts"
        constraints = [
            models.UniqueConstraint(
                fields=["event", "consumer"], name="outbox_consumer_once"
            ),
            models.CheckConstraint(
                condition=Q(consumer__trim__length__gt=0),
                name="outbox_consumer_nonempty",
            ),
        ]
