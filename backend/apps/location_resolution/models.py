from django.conf import settings
from django.db import models
from django.db.models import Q

from apps.security_audit.models import nonblank
from apps.witness_reporting.models import Evidence, EvidencePoint


class LocationEvidence(Evidence):
    point = EvidencePoint(null=True)
    accuracy_m = models.DecimalField(max_digits=10, decimal_places=2, null=True)

    class Meta:
        abstract = True


class Observation(LocationEvidence):
    report = models.ForeignKey("witness_reporting.Report", on_delete=models.PROTECT)
    source = models.CharField(max_length=120)
    observed_at = models.DateTimeField(null=True)
    note = models.TextField(null=True)
    recorded_by = models.ForeignKey(
        settings.AUTH_USER_MODEL, null=True, on_delete=models.PROTECT
    )

    class Meta:
        db_table = "location_observations"
        constraints = [
            nonblank("source", "loc_obs_source"),
            nonblank("note", "loc_obs_note", nullable=True),
            models.CheckConstraint(
                condition=Q(accuracy_m__isnull=True)
                | Q(point__isnull=False, accuracy_m__gte=0),
                name="loc_obs_accuracy",
            ),
        ]


class Resolution(LocationEvidence):
    observation = models.ForeignKey(Observation, on_delete=models.PROTECT)
    revision = models.PositiveIntegerField()
    reviewer = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.PROTECT)
    rationale = models.TextField()

    class Meta:
        db_table = "location_resolutions"
        constraints = [
            models.UniqueConstraint(
                fields=["observation", "revision"], name="loc_res_revision"
            ),
            models.CheckConstraint(
                condition=Q(revision__gt=0), name="loc_res_positive"
            ),
            nonblank("rationale", "loc_res_rationale"),
            models.CheckConstraint(
                condition=Q(accuracy_m__isnull=True)
                | Q(point__isnull=False, accuracy_m__gte=0),
                name="loc_res_accuracy",
            ),
        ]
