from django.conf import settings
from django.db import models

from apps.security_audit.models import nonblank
from apps.witness_reporting.models import Evidence


class DispatchDecision(Evidence):
    incident = models.ForeignKey(
        "incident_reconciliation.Incident", on_delete=models.PROTECT
    )
    actor = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.PROTECT)
    decision = models.CharField(max_length=120)
    rationale = models.TextField()
    operation_id = models.UUIDField()

    class Meta:
        db_table = "dispatch_decisions"
        constraints = [
            models.UniqueConstraint(
                fields=["org", "operation_id"], name="dispatch_scoped_operation"
            ),
            nonblank("decision", "dispatch_decision_nonblank"),
            nonblank("rationale", "dispatch_rationale_nonblank"),
        ]
        indexes = [
            models.Index(
                fields=["org", "incident", "created_at", "id"],
                name="dispatch_incident_history",
            ),
        ]
