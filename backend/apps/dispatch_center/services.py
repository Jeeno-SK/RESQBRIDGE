from django.db import transaction

from apps.identity.services import Rejected
from apps.incident_reconciliation.models import Incident
from apps.incident_reconciliation.services import lock_scope, require_version
from common.audit import record_audit
from common.outbox.services import append_outbox

from .models import DispatchDecision


@transaction.atomic
def record_decision(
    actor, org, identifier, version, operation_id, decision, rationale, correlation
):
    lock_scope(actor, org)
    incident = (
        Incident.objects.select_for_update().filter(org_id=org, pk=identifier).first()
    )
    if incident is None:
        raise Rejected(404, "not_found")
    existing = DispatchDecision.objects.filter(
        org_id=org, operation_id=operation_id
    ).first()
    if existing is not None:
        if (
            existing.incident_id,
            existing.actor_id,
            existing.decision,
            existing.rationale,
        ) != (identifier, actor.pk, decision, rationale):
            raise Rejected(409, "operation_conflict")
        return existing
    require_version(incident, version)
    row = DispatchDecision.objects.create(
        org_id=org,
        incident=incident,
        actor=actor,
        operation_id=operation_id,
        decision=decision,
        rationale=rationale,
    )
    record_audit(
        action="dispatch_decision_recorded",
        target_id=row.pk,
        actor_id=actor.pk,
        org_id=org,
        correlation_id=correlation,
    )
    append_outbox(
        event_type="DispatchDecisionRecorded",
        schema_version=1,
        aggregate_type="dispatch_decisions",
        aggregate_id=row.pk,
        scope_org=org,
        correlation_id=correlation,
        payload={"dispatch_decision_id": str(row.pk)},
    )
    return row
