from django.conf import settings
from django.db import models
from django.db.models import Q

from apps.incident_reconciliation.models import VersionedEvidence
from apps.security_audit.models import nonblank

REVIEW_STATES = ("reviewed", "disputed")


class HazardObservation(VersionedEvidence):
    incident = models.ForeignKey(
        "incident_reconciliation.Incident", on_delete=models.PROTECT
    )
    report = models.ForeignKey(
        "witness_reporting.Report", null=True, on_delete=models.PROTECT
    )
    observed_at = models.DateTimeField()
    source = models.CharField(max_length=120)
    statement = models.TextField()
    supersedes = models.ForeignKey("self", null=True, on_delete=models.PROTECT)
    reviewer = models.ForeignKey(
        settings.AUTH_USER_MODEL, null=True, on_delete=models.PROTECT
    )
    reviewed_at = models.DateTimeField(null=True)
    state = models.CharField(max_length=120, default="reported")

    class Meta:
        db_table = "hazard_observations"
        indexes = [
            models.Index(
                fields=("org", "incident", "created_at", "id"),
                name="hazard_incident_history",
            ),
        ]
        constraints = [
            nonblank("source", "hazard_source_nonblank"),
            nonblank("statement", "hazard_statement_nonblank"),
            models.CheckConstraint(
                condition=Q(version__gt=0), name="hazard_positive_version"
            ),
            models.CheckConstraint(
                condition=Q(
                    state="reported", reviewer__isnull=True, reviewed_at__isnull=True
                )
                | Q(
                    state__in=REVIEW_STATES,
                    reviewer__isnull=False,
                    reviewed_at__isnull=False,
                ),
                name="hazard_review_provenance",
            ),
        ]
