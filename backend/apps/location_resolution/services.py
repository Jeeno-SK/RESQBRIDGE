from decimal import Decimal

from django.db import transaction

from apps.identity.models import Organization
from apps.identity.services import Rejected
from apps.witness_reporting.selectors import select_review_report
from common.audit import record_audit
from common.outbox.services import append_outbox

from .models import Observation, Resolution

MAX_ACCURACY = Decimal("99999999.99")
CENTIMETRE = Decimal("0.01")
SOURCES = ("device", "manual", "unknown", "unavailable", "report")


def valid_accuracy(value):
    if type(value) not in (int, Decimal):
        return False
    metres = Decimal(value)
    return (
        metres.is_finite()
        and 0 <= metres <= MAX_ACCURACY
        and metres == metres.quantize(CENTIMETRE)
    )


def normalize_point(values):
    if "point" not in values:
        if "accuracy_m" in values:
            raise Rejected(422, "accuracy_requires_point")
        return {"point": None, "accuracy_m": None}
    x, y = (float(value) or 0.0 for value in values["point"])
    accuracy = values.get("accuracy_m")
    return {
        "point": f"POINT({x} {y})",
        "accuracy_m": None if accuracy is None else Decimal(accuracy),
    }


def record_evidence(row, event, action, reference, actor, correlation_id):
    append_outbox(
        event_type=event,
        schema_version=1,
        aggregate_type=row._meta.db_table,
        aggregate_id=row.pk,
        scope_org=row.org_id,
        correlation_id=correlation_id,
        payload={reference: str(row.pk)},
    )
    record_audit(
        action=action,
        target_id=row.pk,
        actor_id=actor.pk,
        org_id=row.org_id,
        correlation_id=correlation_id,
    )


@transaction.atomic
def normalize_observation(actor, org_id, report_id, values, correlation_id):
    Organization.objects.select_for_update().filter(pk=org_id).first()
    report = select_review_report(actor, org_id, report_id)
    if report is None:
        raise Rejected(404, "not_found")
    source = values["source"]
    if source == "report":
        if values.keys() - {"source", "report_id"}:
            raise Rejected(422, "invalid_report_observation")
        evidence = {
            "point": report["point"],
            "accuracy_m": report["accuracy_m"],
            "source": report["source"],
            "observed_at": report["observed_at"],
            "note": report["location_note"],
        }
    else:
        evidence = normalize_point(values)
        if source in ("unknown", "unavailable") and evidence["point"] is not None:
            raise Rejected(422, "invalid_location_source")
        if source in ("manual", "device") and evidence["point"] is None:
            raise Rejected(422, "point_required")
        evidence.update(source=source, note=values.get("note", "").strip() or None)
    # Serialize equivalent normalization and retain its first provenance.
    row, created = Observation.objects.get_or_create(
        org_id=org_id, report_id=report_id, recorded_by=actor, **evidence
    )
    if created:
        record_evidence(
            row,
            "LocationObserved",
            "location_observed",
            "observation_id",
            actor,
            correlation_id,
        )
    return row


@transaction.atomic
def resolve_location(actor, org_id, observation_id, values, correlation_id):
    Organization.objects.select_for_update().filter(pk=org_id).first()
    observation = Observation.objects.filter(pk=observation_id, org_id=org_id).first()
    if (
        observation is None
        or select_review_report(actor, org_id, observation.report_id) is None
    ):
        raise Rejected(404, "not_found")
    previous = (
        Resolution.objects.filter(org_id=org_id, observation=observation)
        .order_by("-revision")
        .first()
    )
    row = Resolution.objects.create(
        org_id=org_id,
        observation=observation,
        reviewer=actor,
        revision=1 if previous is None else previous.revision + 1,
        rationale=values["rationale"].strip(),
        **normalize_point(values),
    )
    record_evidence(
        row,
        "LocationReviewed",
        "location_reviewed",
        "resolution_id",
        actor,
        correlation_id,
    )
    return row
