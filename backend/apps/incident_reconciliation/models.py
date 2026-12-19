from django.conf import settings
from django.db import models
from django.db.models import Q

from apps.security_audit.models import nonblank
from apps.witness_reporting.models import Evidence

from .policy import CANDIDATE_STATES, TRANSITIONS


class VersionedEvidence(Evidence):
    version = models.PositiveIntegerField(default=1)

    class Meta:
        abstract = True


class Incident(VersionedEvidence):
    opened_by = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.PROTECT)
    resolution = models.ForeignKey(
        "location_resolution.Resolution", null=True, on_delete=models.PROTECT
    )
    state = models.CharField(max_length=120, default="new")

    class Meta:
        db_table = "incidents"
        indexes = [
            models.Index(
                fields=["org", "state", "created_at", "id"], name="incident_scope_state"
            )
        ]
        constraints = [
            models.CheckConstraint(
                condition=Q(state__in=tuple(TRANSITIONS)), name="incident_valid_state"
            ),
            models.CheckConstraint(
                condition=Q(version__gt=0), name="incident_positive_version"
            ),
        ]


class ReportLink(VersionedEvidence):
    incident = models.ForeignKey(Incident, on_delete=models.PROTECT)
    report = models.ForeignKey("witness_reporting.Report", on_delete=models.PROTECT)
    linked_by = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.PROTECT, related_name="+"
    )
    reason = models.TextField()
    unlinked_at = models.DateTimeField(null=True)
    unlinked_by = models.ForeignKey(
        settings.AUTH_USER_MODEL, null=True, on_delete=models.PROTECT, related_name="+"
    )
    unlink_reason = models.TextField(null=True)

    class Meta:
        db_table = "incident_reports"
        constraints = [
            models.UniqueConstraint(
                fields=["report"],
                condition=Q(unlinked_at__isnull=True),
                name="one_active_report_link",
            ),
            models.CheckConstraint(
                condition=Q(version__gt=0), name="report_link_positive_version"
            ),
            models.CheckConstraint(
                condition=Q(
                    unlinked_at__isnull=True,
                    unlinked_by__isnull=True,
                    unlink_reason__isnull=True,
                )
                | Q(
                    unlinked_at__isnull=False,
                    unlinked_by__isnull=False,
                    unlink_reason__isnull=False,
                ),
                name="report_unlink_provenance",
            ),
            nonblank("reason", "report_link_reason"),
            nonblank("unlink_reason", "report_unlink_reason", nullable=True),
        ]


class MatchCandidate(VersionedEvidence):
    incident = models.ForeignKey(Incident, on_delete=models.PROTECT)
    report = models.ForeignKey("witness_reporting.Report", on_delete=models.PROTECT)
    basis = models.TextField()
    method_version = models.CharField(max_length=120)
    reviewer = models.ForeignKey(
        settings.AUTH_USER_MODEL, null=True, on_delete=models.PROTECT
    )
    reviewed_at = models.DateTimeField(null=True)
    state = models.CharField(max_length=120, default="pending")

    class Meta:
        db_table = "match_candidates"
        indexes = [
            models.Index(
                fields=["incident", "state", "created_at", "id"],
                name="match_incident_state",
            )
        ]
        constraints = [
            models.UniqueConstraint(
                fields=["incident", "report"],
                condition=Q(state="pending"),
                name="one_pending_match",
            ),
            models.CheckConstraint(
                condition=Q(version__gt=0), name="match_positive_version"
            ),
            models.CheckConstraint(
                condition=Q(state__in=CANDIDATE_STATES), name="match_valid_state"
            ),
            nonblank("basis", "match_basis"),
            nonblank("method_version", "match_method_version"),
        ]


class IncidentEvent(Evidence):
    incident = models.ForeignKey(Incident, on_delete=models.PROTECT)
    sequence = models.PositiveIntegerField()
    event_type = models.CharField(max_length=120)
    actor = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.PROTECT)
    link = models.ForeignKey(ReportLink, null=True, on_delete=models.PROTECT)
    prior_state = models.CharField(max_length=120, null=True)
    next_state = models.CharField(max_length=120, null=True)
    rationale = models.TextField()

    class Meta:
        db_table = "incident_events"
        constraints = [
            models.UniqueConstraint(
                fields=["incident", "sequence"], name="incident_event_order"
            ),
            models.CheckConstraint(
                condition=Q(sequence__gt=0), name="incident_event_positive_seq"
            ),
            nonblank("event_type", "incident_event_type"),
            nonblank("prior_state", "incident_prior_state", nullable=True),
            nonblank("next_state", "incident_next_state", nullable=True),
            nonblank("rationale", "incident_event_reason"),
        ]
