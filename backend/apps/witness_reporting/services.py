from datetime import timedelta
from hashlib import sha256
from os import fsync, replace
from pathlib import Path
from tempfile import NamedTemporaryFile
from uuid import NAMESPACE_URL, uuid5

from django.conf import settings
from django.db import transaction
from django.utils import timezone
from django.utils.crypto import constant_time_compare, salted_hmac

from apps.identity.models import Organization
from apps.identity.selectors import check_access, intake_organization
from apps.identity.services import Rejected
from common.audit import record_audit
from common.outbox.services import append_outbox

from .images import clean_image
from .models import Addendum, Attachment, Receipt, Report
from .validation import canonical


def intake_scope():
    organization = intake_organization()
    if organization is None:
        raise Rejected(503, "intake_unavailable")
    return organization.pk


def receipt_digest(org_id, proof):
    return salted_hmac(
        "resqbridge.receipt.v1", f"{org_id}:{proof.hex()}", algorithm="sha256"
    ).hexdigest()


def emit_event(kind, row, correlation_id, audit_action, actor_id):
    is_report = kind == "ReportReceived"
    append_outbox(
        event_type=kind,
        schema_version=1,
        aggregate_type="reports" if is_report else "report_addenda",
        aggregate_id=row.pk,
        scope_org=row.org_id,
        correlation_id=correlation_id,
        payload={"report_id" if is_report else "addendum_id": str(row.pk)},
    )
    record_audit(
        action=audit_action,
        target_id=row.pk,
        actor_id=actor_id,
        org_id=row.org_id,
        correlation_id=correlation_id,
    )


def valid_receipt(report, proof):
    receipt = (
        Receipt.objects.select_for_update()
        .filter(
            report=report,
            org_id=report.org_id,
            revoked_at__isnull=True,
        )
        .first()
    )
    if (
        proof is None
        or receipt is None
        or receipt.expires_at <= timezone.now()
        or not constant_time_compare(
            receipt.verifier,
            receipt_digest(report.org_id, proof),
        )
    ):
        raise Rejected(404, "not_found")
    return receipt


@transaction.atomic
def submit_report(org_id, actor, payload, proof, correlation_id):
    org = (
        Organization.objects.select_for_update()
        .filter(pk=org_id, state="active")
        .first()
    )
    if org is None or (actor is None and (not org.intake or intake_scope() != org.pk)):
        raise Rejected(503, "intake_unavailable")
    if actor and not check_access(actor, org.pk, "reporter"):
        raise Rejected(403, "forbidden")
    if actor is None and proof is None:
        raise Rejected(401, "receipt_proof_required")
    actor_id = actor.pk if actor else None
    fingerprint = salted_hmac(
        "resqbridge.intake.v1", canonical(payload), algorithm="sha256"
    ).hexdigest()
    report, created = Report.objects.get_or_create(
        org=org,
        client_uuid=payload["client_uuid"],
        defaults=payload | {"fingerprint": fingerprint, "reporter_id": actor_id},
    )
    if not created:
        if report.reporter_id != actor_id:
            raise Rejected(404, "not_found")
        if actor is None:
            valid_receipt(report, proof)
        if not constant_time_compare(report.fingerprint, fingerprint):
            raise Rejected(409, "replay_conflict")
        return report
    if actor is None:
        Receipt.objects.create(
            org_id=org.pk,
            report=report,
            verifier=receipt_digest(org.pk, proof),
            expires_at=timezone.now() + timedelta(hours=settings.RECEIPT_HOURS),
        )
    emit_event("ReportReceived", report, correlation_id, "report_received", actor_id)
    return report


def lock_report(report_id, actor, proof):
    report = Report.objects.filter(pk=report_id).first()
    if (
        report is None
        or not Organization.objects.select_for_update()
        .filter(
            pk=report.org_id,
            state="active",
        )
        .exists()
    ):
        raise Rejected(404, "not_found")
    if proof is not None and report.reporter_id is None:
        return report, valid_receipt(report, proof)
    if (
        actor is None
        or actor.pk != report.reporter_id
        or not check_access(actor, report.org_id, "reporter")
    ):
        raise Rejected(404, "not_found")
    return report, None


@transaction.atomic
def select_receipt(report_id, actor, proof):
    report, _ = lock_report(report_id, actor, proof)
    return report


@transaction.atomic
def rotate_receipt(report_id, proof, replacement, correlation_id):
    report, receipt = lock_report(report_id, None, proof)
    verifier = receipt_digest(report.org_id, replacement)
    if Receipt.objects.filter(verifier=verifier).exists():
        raise Rejected(409, "proof_already_used")
    receipt.revoked_at = timezone.now()
    receipt.version += 1
    receipt.save(update_fields=["revoked_at", "version"])
    Receipt.objects.create(
        report=report,
        org_id=report.org_id,
        verifier=verifier,
        expires_at=receipt.expires_at,
    )
    record_audit(
        action="receipt_rotated",
        target_id=report.pk,
        org_id=report.org_id,
        actor_id=None,
        correlation_id=correlation_id,
    )
    return report


@transaction.atomic
def append_addendum(report_id, actor, proof, operation_id, correction, correlation_id):
    report, receipt = lock_report(report_id, actor, proof)
    author_id = None if receipt else actor.pk
    row, created = Addendum.objects.get_or_create(
        report=report,
        operation_id=operation_id,
        defaults={
            "org_id": report.org_id,
            "author_id": author_id,
            "receipt": receipt,
            "correction": correction,
        },
    )
    if not created and (row.correction != correction or row.author_id != author_id):
        raise Rejected(409, "replay_conflict")
    if created:
        emit_event(
            "AddendumRecorded", row, correlation_id, "report_addendum", author_id
        )
    return row


def attach_image(report_id, actor, org_id, artifact, media_type, correlation_id):
    sanitized = clean_image(artifact, media_type)
    checksum = sha256(sanitized).hexdigest()
    key = uuid5(NAMESPACE_URL, f"resqbridge:attachment:{report_id}:{checksum}").hex
    destination = settings.ATTACHMENT_ROOT / key
    with transaction.atomic():
        report, _ = lock_report(report_id, actor, None)
        if report.org_id != org_id:
            raise Rejected(404, "not_found")
        row, created = Attachment.objects.get_or_create(
            org_id=org_id,
            storage_key=key,
            defaults={
                "report": report,
                "media_type": media_type,
                "byte_count": len(sanitized),
                "checksum": checksum,
            },
        )
        if created:
            record_audit(
                action="report_attachment",
                target_id=row.pk,
                actor_id=actor.pk,
                org_id=org_id,
                correlation_id=correlation_id,
            )
        # Publish only after validation and audit, before committing the metadata.
        # A retry reuses the same private key if interrupted during commit.
        temporary = None
        try:
            if created or not destination.is_file():
                with NamedTemporaryFile(dir=destination.parent, delete=False) as file:
                    temporary = file.name
                    file.write(sanitized)
                    file.flush()
                    fsync(file.fileno())
                replace(temporary, destination)
                temporary = None
        except OSError as error:
            raise Rejected(503, "attachment_storage_unavailable") from error
        finally:
            if temporary:
                Path(temporary).unlink(missing_ok=True)
    return row
