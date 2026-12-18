import uuid

from django.db import models


class IdempotencyRecord(models.Model):
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    created_at = models.DateTimeField(auto_now_add=True)
    org = models.ForeignKey("identity.Organization", on_delete=models.PROTECT)
    operation = models.CharField(max_length=120)
    principal_digest = models.CharField(max_length=64)
    client_uuid = models.UUIDField()
    fingerprint = models.CharField(max_length=64)
    result = models.ForeignKey(
        "witness_reporting.Report", null=True, on_delete=models.PROTECT
    )
    expires_at = models.DateTimeField(db_index=True)
    state = models.CharField(max_length=120, default="processing")
    version = models.PositiveIntegerField(default=1)

    class Meta:
        db_table = "idempotency_records"
        constraints = [
            models.UniqueConstraint(
                fields=("org", "operation", "principal_digest", "client_uuid"),
                name="offline_replay_scope_unique",
            ),
            models.CheckConstraint(
                condition=models.Q(
                    state__in=("processing", "failed"), result__isnull=True
                )
                | models.Q(state="complete", result__isnull=False),
                name="offline_replay_result_state",
            ),
            models.CheckConstraint(
                condition=models.Q(operation="API-015"), name="offline_replay_operation"
            ),
            models.CheckConstraint(
                condition=models.Q(
                    principal_digest__regex=r"^[0-9a-f]{64}$",
                    fingerprint__regex=r"^[0-9a-f]{64}$",
                ),
                name="offline_replay_digests",
            ),
            models.CheckConstraint(
                condition=models.Q(expires_at__gt=models.F("created_at")),
                name="offline_replay_expiry_order",
            ),
            models.CheckConstraint(
                condition=models.Q(version__gt=0),
                name="offline_replay_version_positive",
            ),
        ]
