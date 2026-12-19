from django.db import transaction
from django.utils import timezone

from apps.identity.services import Rejected
from apps.incident_reconciliation.selectors import has_active_report_link
from apps.incident_reconciliation.services import (
    incident_in_scope,
    lock_scope,
    require_version,
)
from common.audit import record_audit
from common.outbox.services import append_outbox

from .models import REVIEW_STATES, HazardObservation


def record_evidence(row, actor, correlation, event, action):
    record_audit(
        action=action,
        target_id=row.pk,
        actor_id=actor.pk,
        org_id=row.org_id,
        correlation_id=correlation,
    )
    append_outbox(
        event_type=event,
        schema_version=1,
        aggregate_type="hazard_observations",
        aggregate_id=row.pk,
        scope_org=row.org_id,
        correlation_id=correlation,
        payload={"hazard_id": str(row.pk)},
    )


@transaction.atomic
def record_hazard(actor, org, incident_id, observation, correlation):
    lock_scope(actor, org)
    incident = incident_in_scope(org, incident_id, for_update=True)
    report = observation.get("report_id")
    if report is not None and not has_active_report_link(org, incident.pk, report):
        raise Rejected(404, "not_found")
    previous = observation.get("supersedes_id")
    if (
        previous is not None
        and not HazardObservation.objects.filter(
            org_id=org,
            incident=incident,
            pk=previous,
        ).exists()
    ):
        raise Rejected(404, "not_found")
    row = HazardObservation.objects.create(org_id=org, incident=incident, **observation)
    record_evidence(row, actor, correlation, "HazardReported", "hazard_reported")
    return row


@transaction.atomic
def review_hazard(actor, org, identifier, version, state, correlation):
    lock_scope(actor, org)
    row = HazardObservation.objects.filter(
        org_id=org,
        incident__org_id=org,
        pk=identifier,
    ).first()
    if row is None:
        raise Rejected(404, "not_found")
    incident_in_scope(org, row.incident_id, for_update=True)
    require_version(row, version)
    if row.state != "reported" or state not in REVIEW_STATES:
        raise Rejected(409, "invalid_hazard_transition")
    row.state = state
    row.version += 1
    row.reviewer = actor
    row.reviewed_at = timezone.now()
    row.save(update_fields=("state", "version", "reviewer", "reviewed_at"))
    record_evidence(row, actor, correlation, "HazardReviewed", "hazard_reviewed")
    return row
