from django.db import transaction
from django.utils import timezone

from apps.dispatch_center.selectors import select_assignment_decision
from apps.identity.models import Membership, Organization
from apps.identity.selectors import check_access
from apps.identity.services import Rejected
from apps.incident_reconciliation.services import lock_scope, require_version
from common.audit import record_audit
from common.outbox.services import append_outbox

from .models import ACTIVE, TRANSITIONS, Assignment, Resource, ResourceStatusEvent

ELIGIBLE_INCIDENTS = ("under_review", "verified", "coordinating")
DISPATCHER_ACTIONS = ("reserved", "cancelled")


def resource_in_scope(org, identifier, *, lock=False):
    rows = Resource.objects.filter(pk=identifier, org_id=org)
    if lock:
        rows = rows.select_for_update()
    row = rows.first()
    if row is None:
        raise Rejected(404, "not_found")
    return row


def active_reservation(resource):
    return Assignment.objects.filter(
        resource=resource, org_id=resource.org_id, state__in=ACTIVE
    )


def record(resource, actor, previous, following, correlation, *, assignment=None):
    last = (
        ResourceStatusEvent.objects.filter(resource=resource)
        .order_by("-sequence")
        .first()
    )
    action = "assignment_changed" if assignment else "resource_status_changed"
    ResourceStatusEvent.objects.create(
        org_id=resource.org_id,
        resource=resource,
        assignment=assignment,
        actor=actor,
        sequence=last.sequence + 1 if last else 1,
        prior_state=previous,
        next_state=following,
        reason=f"Assignment {following}" if assignment else f"Resource {following}",
    )
    record_audit(
        action=action,
        target_id=(assignment or resource).pk,
        actor_id=actor.pk,
        org_id=resource.org_id,
        correlation_id=correlation,
    )
    if assignment:
        append_outbox(
            event_type="ResourceReserved"
            if following == "reserved"
            else "AssignmentChanged",
            schema_version=1,
            aggregate_type="assignments",
            aggregate_id=assignment.pk,
            scope_org=resource.org_id,
            correlation_id=correlation,
            payload={"assignment_id": str(assignment.pk)},
        )


@transaction.atomic
def create_resource(actor, org, code, category, correlation):
    lock_scope(actor, org)
    row = Resource.objects.filter(org_id=org, code=code).first()
    if row:
        if row.category != category:
            raise Rejected(409, "resource_code_conflict")
        return row
    row = Resource.objects.create(org_id=org, code=code, category=category)
    record(row, actor, None, row.state, correlation)
    return row


@transaction.atomic
def update_resource(actor, org, identifier, version, state, correlation):
    lock_scope(actor, org)
    row = resource_in_scope(org, identifier, lock=True)
    require_version(row, version)
    if state == row.state:
        return row
    previous = row.state
    row.state = state
    row.version += 1
    row.save(update_fields=["state", "version"])
    record(row, actor, previous, state, correlation)
    return row


def require_available(resource):
    if resource.state != "available" or active_reservation(resource).exists():
        raise Rejected(409, "resource_unavailable")


def active_responder(org, membership_id):
    return Membership.objects.filter(
        pk=membership_id,
        org_id=org,
        role="responder",
        state="active",
        user__is_active=True,
        org__state="active",
    ).first()


@transaction.atomic
def propose_assignment(actor, org, resource_id, decision_id, responder_id, correlation):
    lock_scope(actor, org)
    resource = resource_in_scope(org, resource_id, lock=True)
    decision = select_assignment_decision(actor, org, decision_id)
    if decision is None or active_responder(org, responder_id) is None:
        raise Rejected(404, "not_found")
    previous = Assignment.objects.filter(
        org_id=org,
        resource=resource,
        decision=decision,
        responder_id=responder_id,
        assigned_by=actor,
    ).first()
    if previous is not None:
        return previous
    if decision.incident.state not in ELIGIBLE_INCIDENTS:
        raise Rejected(409, "incident_ineligible")
    require_available(resource)
    row = Assignment.objects.create(
        org_id=org,
        resource=resource,
        decision=decision,
        responder_id=responder_id,
        assigned_by=actor,
    )
    record(resource, actor, None, row.state, correlation, assignment=row)
    return row


def authorized_assignment(actor, identifier, org=None):
    rows = Assignment.objects.filter(
        pk=identifier,
        org__state="active",
    ).select_related("resource", "decision", "responder")
    if org is not None:
        rows = rows.filter(org_id=org)
    row = rows.first()
    if row is None or any(
        parent.org_id != row.org_id
        for parent in (row.resource, row.decision, row.responder)
    ):
        raise Rejected(404, "not_found")
    dispatcher = check_access(actor, row.org_id, "dispatcher")
    membership = active_responder(row.org_id, row.responder_id)
    exact = membership is not None and membership.user_id == actor.pk
    if not (dispatcher or exact):
        raise Rejected(404, "not_found")
    return row, dispatcher, exact


@transaction.atomic
def transition_assignment(actor, identifier, org, version, state, correlation):
    candidate, _, _ = authorized_assignment(actor, identifier, org)
    Organization.objects.select_for_update().filter(
        pk=candidate.org_id, state="active"
    ).first()
    resource = resource_in_scope(candidate.org_id, candidate.resource_id, lock=True)
    Assignment.objects.select_for_update().get(pk=identifier, org_id=resource.org_id)
    row, dispatcher, exact = authorized_assignment(actor, identifier, resource.org_id)
    if not (dispatcher if state in DISPATCHER_ACTIONS else exact):
        raise Rejected(403, "forbidden")
    if row.state == state and row.version in (version, version + 1):
        last = row.resourcestatusevent_set.order_by("-sequence").first()
        if last and last.actor_id == actor.pk:
            return row
    require_version(row, version)
    if state not in TRANSITIONS[row.state]:
        raise Rejected(409, "invalid_assignment_transition")
    if state == "reserved":
        decision = select_assignment_decision(actor, row.org_id, row.decision_id)
        if decision is None or decision.incident.state not in ELIGIBLE_INCIDENTS:
            raise Rejected(409, "incident_ineligible")
        if active_responder(row.org_id, row.responder_id) is None:
            raise Rejected(409, "responder_unavailable")
        require_available(resource)
    previous = row.state
    row.state = state
    row.version += 1
    if state == "accepted":
        row.accepted_by = actor
        row.accepted_at = timezone.now()
    row.save(update_fields=["state", "version", "accepted_by", "accepted_at"])
    if (previous in ACTIVE) != (state in ACTIVE):
        resource.version += 1
        resource.save(update_fields=["version"])
    record(resource, actor, previous, state, correlation, assignment=row)
    return row
