from django.conf import settings
from django.db import models
from django.db.models import Q

from apps.security_audit.models import nonblank
from apps.witness_reporting.models import Evidence

ACTIVE = ("reserved", "accepted", "active")
OPEN = ("proposed", *ACTIVE)
TRANSITIONS = {
    "proposed": ("reserved", "cancelled"),
    "reserved": ("accepted", "declined", "cancelled"),
    "accepted": ("active", "cancelled"),
    "active": ("completed", "cancelled"),
    "completed": (),
    "declined": (),
    "cancelled": (),
}


class Resource(Evidence):
    code = models.CharField(max_length=120)
    category = models.CharField(max_length=120)
    state = models.CharField(max_length=120, default="available")
    version = models.PositiveIntegerField(default=1)

    class Meta:
        db_table = "resources"
        constraints = [
            nonblank("code", "resource_code_nonblank"),
            nonblank("category", "resource_category_nonblank"),
            models.CheckConstraint(
                condition=Q(state__in=("available", "offline")),
                name="resource_valid_state",
            ),
            models.CheckConstraint(
                condition=Q(version__gt=0), name="resource_positive_version"
            ),
            models.UniqueConstraint(
                fields=["org", "code"], name="resource_unique_code"
            ),
        ]
        indexes = [
            models.Index(
                fields=["org", "category", "state"], name="resource_scope_category"
            )
        ]


class Assignment(Evidence):
    resource = models.ForeignKey(Resource, on_delete=models.PROTECT)
    decision = models.ForeignKey(
        "dispatch_center.DispatchDecision", on_delete=models.PROTECT
    )
    responder = models.ForeignKey("identity.Membership", on_delete=models.PROTECT)
    assigned_by = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.PROTECT, related_name="+"
    )
    accepted_by = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.PROTECT, related_name="+", null=True
    )
    accepted_at = models.DateTimeField(null=True)
    state = models.CharField(max_length=120, default="proposed")
    version = models.PositiveIntegerField(default=1)

    class Meta:
        db_table = "assignments"
        constraints = [
            models.CheckConstraint(
                condition=Q(state__in=tuple(TRANSITIONS)), name="assignment_valid_state"
            ),
            models.CheckConstraint(
                condition=Q(version__gt=0), name="assignment_positive_version"
            ),
            models.UniqueConstraint(
                fields=["resource"],
                condition=Q(state__in=ACTIVE),
                name="assignment_one_active_resource",
            ),
            models.CheckConstraint(
                condition=(
                    ~Q(state__in=("accepted", "active", "completed"))
                    | Q(accepted_at__isnull=False, accepted_by__isnull=False)
                ),
                name="assignment_requires_acceptance",
            ),
        ]
        indexes = [
            models.Index(
                fields=["org", "state", "created_at"], name="assignment_scope_state"
            )
        ]


class ResourceStatusEvent(Evidence):
    resource = models.ForeignKey(Resource, on_delete=models.PROTECT)
    assignment = models.ForeignKey(Assignment, on_delete=models.PROTECT, null=True)
    actor = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.PROTECT)
    sequence = models.PositiveIntegerField()
    prior_state = models.CharField(max_length=120, null=True)
    next_state = models.CharField(max_length=120)
    reason = models.TextField()

    class Meta:
        db_table = "resource_status_events"
        constraints = [
            models.CheckConstraint(
                condition=Q(sequence__gt=0), name="resource_event_positive_sequence"
            ),
            nonblank("prior_state", "resource_event_prior_nonblank", nullable=True),
            nonblank("next_state", "resource_event_next_nonblank"),
            nonblank("reason", "resource_event_reason_nonblank"),
            models.UniqueConstraint(
                fields=["resource", "sequence"], name="resource_event_unique_sequence"
            ),
        ]
