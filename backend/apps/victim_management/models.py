from django.conf import settings
from django.db import models

from apps.security_audit.models import nonblank
from apps.witness_reporting.models import Evidence


class Victim(Evidence):
    incident = models.ForeignKey(
        "incident_reconciliation.Incident", on_delete=models.PROTECT
    )
    alias = models.CharField(max_length=120)

    class Meta:
        db_table = "victims"
        indexes = [
            models.Index(
                fields=("org", "incident", "created_at", "id"),
                name="victim_incident_page",
            ),
        ]
        constraints = [
            nonblank("alias", "victim_alias_nonblank"),
            models.UniqueConstraint(
                fields=("incident", "alias"), name="victim_incident_alias_unique"
            ),
        ]


class VictimObservation(Evidence):
    victim = models.ForeignKey(Victim, on_delete=models.PROTECT)
    observer = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.PROTECT)
    observed_at = models.DateTimeField()
    observation = models.TextField()

    class Meta:
        db_table = "victim_observations"
        indexes = [
            models.Index(
                fields=("org", "victim", "created_at", "id"),
                name="victim_observation_page",
            ),
        ]
        constraints = [nonblank("observation", "victim_observation_nonblank")]
