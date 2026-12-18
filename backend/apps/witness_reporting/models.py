from uuid import uuid4

from django.conf import settings
from django.db import models
from django.db.models import F, Q

from apps.security_audit.models import nonblank


class EvidencePoint(models.TextField):
    """Persist WGS84 as PostGIS geography without client GIS libraries."""

    def db_type(self, connection):
        return "geography(Point,4326)" if connection.vendor == "postgresql" else "text"

    def get_placeholder(self, value, compiler, connection):
        return "ST_GeogFromText(%s)" if connection.vendor == "postgresql" else "%s"

    def select_format(self, compiler, sql, params):
        if compiler.connection.vendor == "postgresql":
            return f"ST_AsText({sql}::geometry)", params
        return sql, params


class Evidence(models.Model):
    id = models.UUIDField(primary_key=True, default=uuid4, editable=False)
    created_at = models.DateTimeField(auto_now_add=True)
    org = models.ForeignKey("identity.Organization", on_delete=models.PROTECT)

    class Meta:
        abstract = True


class Report(Evidence):
    client_uuid = models.UUIDField()
    fingerprint = models.CharField(max_length=64)
    reporter = models.ForeignKey(
        settings.AUTH_USER_MODEL, null=True, on_delete=models.PROTECT
    )
    description = models.TextField()
    language = models.CharField(max_length=2)
    observed_at = models.DateTimeField(null=True)
    victim_estimate = models.PositiveIntegerField(null=True)
    point = EvidencePoint(null=True)
    accuracy_m = models.DecimalField(max_digits=10, decimal_places=2, null=True)
    source = models.CharField(max_length=120)
    location_note = models.TextField(null=True)
    hazards = models.TextField(null=True)

    class Meta:
        db_table = "reports"
        indexes = [
            models.Index(
                fields=["org", "created_at", "id"], name="report_scope_history"
            )
        ]
        constraints = [
            models.UniqueConstraint(
                fields=["org", "client_uuid"], name="report_scope_uuid"
            ),
            models.CheckConstraint(
                condition=Q(fingerprint__regex=r"^[a-f0-9]{64}$"), name="report_hash"
            ),
            nonblank("description", "report_description"),
            nonblank("location_note", "report_location_note", nullable=True),
            nonblank("hazards", "report_hazards", nullable=True),
            models.CheckConstraint(
                condition=Q(language__in=["en", "ta"]), name="report_language"
            ),
            models.CheckConstraint(
                condition=Q(source__in=["device", "manual", "unknown", "unavailable"]),
                name="report_source",
            ),
            models.CheckConstraint(
                condition=Q(accuracy_m__isnull=True)
                | Q(point__isnull=False, accuracy_m__gte=0),
                name="report_accuracy",
            ),
        ]


class Receipt(Evidence):
    report = models.ForeignKey(Report, on_delete=models.PROTECT)
    verifier = models.CharField(max_length=64, unique=True)
    expires_at = models.DateTimeField()
    revoked_at = models.DateTimeField(null=True)
    version = models.PositiveIntegerField(default=1)

    class Meta:
        db_table = "report_receipts"
        constraints = [
            models.UniqueConstraint(
                fields=["report"],
                condition=Q(revoked_at__isnull=True),
                name="receipt_active_per_report",
            ),
            models.CheckConstraint(
                condition=Q(verifier__regex=r"^[a-f0-9]{64}$"), name="receipt_verifier"
            ),
            models.CheckConstraint(
                condition=Q(expires_at__gt=F("created_at")), name="receipt_expiry"
            ),
            models.CheckConstraint(condition=Q(version__gt=0), name="receipt_version"),
        ]


class Addendum(Evidence):
    report = models.ForeignKey(Report, on_delete=models.PROTECT)
    author = models.ForeignKey(
        settings.AUTH_USER_MODEL, null=True, on_delete=models.PROTECT
    )
    receipt = models.ForeignKey(Receipt, null=True, on_delete=models.PROTECT)
    correction = models.TextField()
    operation_id = models.UUIDField()

    class Meta:
        db_table = "report_addenda"
        constraints = [
            models.UniqueConstraint(
                fields=["report", "operation_id"], name="addendum_operation"
            ),
            nonblank("correction", "addendum_correction"),
            models.CheckConstraint(
                condition=Q(author__isnull=True, receipt__isnull=False)
                | Q(author__isnull=False, receipt__isnull=True),
                name="addendum_one_author",
            ),
        ]


class Attachment(Evidence):
    report = models.ForeignKey(Report, on_delete=models.PROTECT)
    storage_key = models.CharField(max_length=120)
    media_type = models.CharField(max_length=120)
    byte_count = models.PositiveBigIntegerField()
    checksum = models.CharField(max_length=64)

    class Meta:
        db_table = "attachments"
        constraints = [
            models.UniqueConstraint(
                fields=["org", "storage_key"], name="attachment_scope_key"
            ),
            nonblank("storage_key", "attachment_key"),
            nonblank("media_type", "attachment_type"),
            models.CheckConstraint(
                condition=Q(checksum__regex=r"^[a-f0-9]{64}$"),
                name="attachment_checksum",
            ),
        ]
