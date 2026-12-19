from datetime import timedelta

from django.db import transaction
from django.utils import timezone
from django.utils.crypto import constant_time_compare, salted_hmac

from apps.identity.models import Organization
from apps.identity.services import Rejected
from apps.witness_reporting.services import submit_report
from apps.witness_reporting.validation import canonical

from .models import IdempotencyRecord


@transaction.atomic
def replay(org, actor, payload, proof, correlation_id):
    # Match the M03 lock order for both ordinary submissions and queued retries.
    if (
        not Organization.objects.select_for_update()
        .filter(pk=org, state="active")
        .exists()
    ):
        raise Rejected(503, "intake_unavailable")
    if actor is None and proof is None:
        raise Rejected(401, "receipt_proof_required")
    principal = f"account:{actor.pk}" if actor else f"proof:{proof.hex()}"
    digest = salted_hmac(
        "resqbridge.offline.principal.v1", f"{org}:{principal}", algorithm="sha256"
    ).hexdigest()
    fingerprint = salted_hmac(
        "resqbridge.offline.payload.v1", canonical(payload), algorithm="sha256"
    ).hexdigest()
    record, created = IdempotencyRecord.objects.get_or_create(
        org_id=org,
        operation="API-015",
        principal_digest=digest,
        client_uuid=payload["client_uuid"],
        defaults={
            "fingerprint": fingerprint,
            "expires_at": timezone.now() + timedelta(hours=24),
        },
    )
    # Revalidate authorization and original evidence even for a completed record.
    report = submit_report(org, actor, payload, proof, correlation_id)
    if created:
        record.result = report
        record.state = "complete"
        record.version = 2
        record.save(update_fields=("result", "state", "version"))
    elif (
        record.state != "complete"
        or record.result_id != report.pk
        or not constant_time_compare(record.fingerprint, fingerprint)
        or record.expires_at <= timezone.now()
    ):
        raise Rejected(409, "replay_conflict")
    return report
