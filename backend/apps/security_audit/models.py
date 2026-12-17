from uuid import uuid4

from django.conf import settings
from django.db import models
from django.db.models import Q, Value
from django.db.models.functions import Length, Trim
from django.db.models.lookups import GreaterThan


def nonblank(field, name, nullable=False):
    condition = GreaterThan(Length(Trim(field)), Value(0))
    if nullable:
        condition = Q(**{field + "__isnull": True}) | Q(condition)
    return models.CheckConstraint(condition=condition, name=name)


class Evidence(models.Model):
    id = models.UUIDField(primary_key=True, default=uuid4, editable=False)
    created_at = models.DateTimeField(auto_now_add=True)
    org = models.ForeignKey(
        "identity.Organization", on_delete=models.PROTECT, null=True
    )
    actor = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.PROTECT, null=True
    )
    action = models.CharField(max_length=120)
    correlation_id = models.UUIDField()
    outcome = models.CharField(max_length=120)
    metadata = models.JSONField()

    class Meta:
        abstract = True


class AuditEvent(Evidence):
    target_type = models.CharField(max_length=120)
    target_id = models.UUIDField()

    class Meta:
        db_table = "audit_events"
        indexes = [
            models.Index(fields=["org", "created_at", "id"], name="audit_org_history")
        ]
        constraints = [
            nonblank("action", "audit_action_valid"),
            nonblank("target_type", "audit_target_valid"),
            nonblank("outcome", "audit_outcome_valid"),
        ]


class SecurityEvent(Evidence):
    target_type = models.CharField(max_length=120, null=True)
    target_id = models.UUIDField(null=True)

    class Meta:
        db_table = "security_events"
        indexes = [
            models.Index(
                fields=["org", "created_at", "id"], name="security_org_history"
            ),
            models.Index(fields=["correlation_id"], name="security_correlation"),
        ]
        constraints = [
            nonblank("action", "security_action_valid"),
            nonblank("target_type", "security_target_valid", nullable=True),
            nonblank("outcome", "security_outcome_valid"),
        ]


class RateCounter(models.Model):
    key = models.CharField(max_length=64, primary_key=True)
    window_end = models.BigIntegerField(db_index=True)
    count = models.PositiveIntegerField()

    class Meta:
        db_table = "security_rate_counters"
