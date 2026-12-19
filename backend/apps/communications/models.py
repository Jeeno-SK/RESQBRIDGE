from django.conf import settings
from django.db import models
from django.db.models import Q

from apps.security_audit.models import nonblank
from apps.witness_reporting.models import Evidence

STATES = ("queued", "sent", "delivered", "acknowledged", "failed")


class Message(Evidence):
    incident = models.ForeignKey(
        "incident_reconciliation.Incident", on_delete=models.PROTECT
    )
    recipient = models.ForeignKey("identity.Membership", on_delete=models.PROTECT)
    source_event = models.ForeignKey("outbox.OutboxEvent", on_delete=models.PROTECT)
    template = models.CharField(max_length=120)
    state = models.CharField(max_length=120, default="queued")
    version = models.PositiveIntegerField(default=1)

    class Meta:
        db_table = "messages"
        constraints = [
            nonblank("template", "message_template_nonblank"),
            models.CheckConstraint(
                condition=Q(state__in=STATES), name="message_state_valid"
            ),
            models.CheckConstraint(
                condition=Q(version__gt=0), name="message_version_positive"
            ),
            models.UniqueConstraint(
                fields=["source_event", "recipient"], name="message_origin_recipient"
            ),
        ]
        indexes = [
            models.Index(
                fields=["org", "state", "created_at"], name="message_org_state"
            )
        ]


class DeliveryAttempt(Evidence):
    message = models.ForeignKey(Message, on_delete=models.PROTECT)
    attempt = models.PositiveIntegerField()
    outcome = models.CharField(max_length=120)
    error_code = models.CharField(max_length=120, null=True)
    next_retry_at = models.DateTimeField(null=True)

    class Meta:
        db_table = "delivery_attempts"
        constraints = [
            models.CheckConstraint(
                condition=Q(attempt__gt=0), name="delivery_attempt_positive"
            ),
            nonblank("outcome", "delivery_outcome_nonblank"),
            nonblank("error_code", "delivery_error_nonblank", nullable=True),
            models.UniqueConstraint(
                fields=["message", "attempt"], name="delivery_unique_attempt"
            ),
        ]


class MessageAcknowledgement(Evidence):
    message = models.OneToOneField(Message, on_delete=models.PROTECT)
    actor = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.PROTECT)

    class Meta:
        db_table = "message_acknowledgements"
