from django.db import transaction
from django.utils import timezone

from apps.identity.models import Organization
from apps.identity.selectors import check_access
from apps.identity.services import Rejected
from apps.location_resolution.selectors import select_resolution
from apps.witness_reporting.selectors import select_review_report
from common.audit import record_audit
from common.outbox.services import append_outbox

from .closure import require_no_open_assignments
from .matching import generate_candidates
from .models import Incident, IncidentEvent, MatchCandidate, ReportLink
from .policy import REVIEW_STATES, TRANSITIONS


def lock_scope(actor, org):
    Organization.objects.select_for_update().filter(pk=org, state="active").first()
    if not check_access(actor, org, "dispatcher"):
        raise Rejected(403, "forbidden")


def incident_in_scope(org, identifier, *, for_update=False):
    rows = Incident.objects.filter(org_id=org, pk=identifier)
    row = (rows.select_for_update() if for_update else rows).first()
    if row is None:
        raise Rejected(404, "not_found")
    return row


def require_version(row, version):
    if row.version != version:
        raise Rejected(412, "version_mismatch")


def require_review(incident, states=REVIEW_STATES):
    if incident.state not in states:
        raise Rejected(409, "review_unavailable")


def record(
    incident,
    actor,
    action,
    correlation,
    reason,
    *,
    link=None,
    candidate=None,
    prior=None,
    following=None,
    event=None,
):
    last = incident.incidentevent_set.order_by("-sequence").first()
    IncidentEvent.objects.create(
        org_id=incident.org_id,
        incident=incident,
        actor=actor,
        sequence=1 if last is None else last.sequence + 1,
        event_type=action,
        link=link,
        prior_state=prior,
        next_state=following,
        rationale=reason,
    )
    target = link or candidate or incident
    record_audit(
        action=action,
        target_id=target.pk,
        actor_id=actor.pk,
        org_id=incident.org_id,
        correlation_id=correlation,
    )
    if event:
        field = "association_id" if link else "incident_id"
        append_outbox(
            event_type=event,
            schema_version=1,
            aggregate_type=target._meta.db_table,
            aggregate_id=target.pk,
            scope_org=incident.org_id,
            correlation_id=correlation,
            payload={field: str(target.pk)},
        )


@transaction.atomic
def open_incident(actor, org, resolution_id, correlation):
    lock_scope(actor, org)
    if resolution_id:
        anchor = select_resolution(actor, org, resolution_id)
        if anchor is None:
            raise Rejected(404, "not_found")
        existing = (
            Incident.objects.filter(
                org_id=org, resolution__observation__report_id=anchor["report_id"]
            )
            .exclude(state__in=("cancelled", "dismissed"))
            .order_by("created_at", "id")
            .first()
        )
        if existing:
            if (
                existing.opened_by_id == actor.pk
                and existing.resolution_id == resolution_id
            ):
                return existing
            raise Rejected(409, "reviewed_location_already_used")
        if ReportLink.objects.filter(
            report_id=anchor["report_id"], unlinked_at__isnull=True
        ).exists():
            raise Rejected(409, "report_already_linked")
    row = Incident.objects.create(
        org_id=org, opened_by=actor, resolution_id=resolution_id
    )
    reason = (
        f"Opened using reviewed location {resolution_id}"
        if resolution_id
        else "Opened for review"
    )
    record(
        row,
        actor,
        "incident_opened",
        correlation,
        reason,
        following="new",
        event="IncidentChanged",
    )
    generate_candidates(row, actor)
    return row


@transaction.atomic
def refresh_candidates(actor, org, identifier):
    lock_scope(actor, org)
    incident = incident_in_scope(org, identifier)
    require_review(incident)
    generate_candidates(incident, actor)


@transaction.atomic
def review_candidate(actor, org, identifier, version, state, correlation):
    lock_scope(actor, org)
    row = MatchCandidate.objects.filter(
        pk=identifier, org_id=org, incident__org_id=org, report__org_id=org
    ).first()
    if row is None:
        raise Rejected(404, "not_found")
    require_version(row, version)
    require_review(row.incident)
    if row.state != "pending":
        raise Rejected(409, "candidate_already_reviewed")
    if (
        state == "accepted"
        and not ReportLink.objects.filter(
            org_id=org,
            report_id=row.report_id,
            incident=row.incident,
            unlinked_at__isnull=True,
        ).exists()
    ):
        raise Rejected(409, "explicit_report_link_required")
    row.state = state
    row.reviewer = actor
    row.reviewed_at = timezone.now()
    row.version += 1
    row.save(update_fields=["state", "reviewer", "reviewed_at", "version"])
    incident = row.incident
    incident.version += 1
    incident.save(update_fields=["version"])
    record(
        incident,
        actor,
        "candidate_reviewed",
        correlation,
        f"{state.capitalize()} candidate {row.pk}",
        candidate=row,
    )
    return row


@transaction.atomic
def link_report(actor, org, identifier, report_id, reason, correlation):
    lock_scope(actor, org)
    incident = incident_in_scope(org, identifier)
    require_review(incident)
    if select_review_report(actor, org, report_id) is None:
        raise Rejected(404, "not_found")
    current = ReportLink.objects.filter(
        report_id=report_id, unlinked_at__isnull=True
    ).first()
    if current:
        if (
            current.incident_id == incident.pk
            and current.linked_by_id == actor.pk
            and current.reason == reason
        ):
            return current
        raise Rejected(409, "report_already_linked")
    row = ReportLink.objects.create(
        org_id=org,
        incident=incident,
        report_id=report_id,
        linked_by=actor,
        reason=reason,
    )
    incident.version += 1
    incident.save(update_fields=["version"])
    record(
        incident,
        actor,
        "report_linked",
        correlation,
        reason,
        link=row,
        event="ReportLinked",
    )
    generate_candidates(incident, actor)
    return row


@transaction.atomic
def unlink_report(actor, org, identifier, version, reason, correlation):
    lock_scope(actor, org)
    row = ReportLink.objects.filter(
        pk=identifier, org_id=org, incident__org_id=org, report__org_id=org
    ).first()
    if row is None:
        raise Rejected(404, "not_found")
    incident = row.incident
    require_version(row, version)
    require_review(incident, ("under_review",))
    if row.unlinked_at is not None:
        raise Rejected(409, "link_already_closed")
    row.unlinked_at = timezone.now()
    row.unlinked_by = actor
    row.unlink_reason = reason
    row.version += 1
    row.save(update_fields=["unlinked_at", "unlinked_by", "unlink_reason", "version"])
    incident.version += 1
    fields = ["version"]
    if (
        incident.resolution_id
        and incident.resolution.observation.report_id == row.report_id
    ):
        incident.resolution = None
        fields.append("resolution")
    incident.save(update_fields=fields)
    record(
        incident,
        actor,
        "report_unlinked",
        correlation,
        reason,
        link=row,
        event="ReportUnlinked",
    )
    return row


@transaction.atomic
def transition(actor, org, identifier, version, state, resolution_id, correlation):
    lock_scope(actor, org)
    row = incident_in_scope(org, identifier)
    require_version(row, version)
    if state not in TRANSITIONS[row.state]:
        raise Rejected(409, "invalid_incident_transition")
    if state == "closed":
        require_no_open_assignments(actor, org, row.pk)
    previous = row.state
    active = row.reportlink_set.filter(org_id=org, unlinked_at__isnull=True)
    if state == "verified" and not active.exists():
        raise Rejected(409, "linked_evidence_required")
    if resolution_id:
        resolution = select_resolution(actor, org, resolution_id)
        if (
            resolution is None
            or not active.filter(report_id=resolution["report_id"]).exists()
        ):
            raise Rejected(404, "not_found")
        row.resolution_id = resolution_id
    if (
        state == "verified"
        and row.resolution_id
        and not active.filter(report_id=row.resolution.observation.report_id).exists()
    ):
        raise Rejected(409, "reviewed_location_not_linked")
    row.state = state
    row.version += 1
    row.save(update_fields=["state", "version", "resolution"])
    reason = f"Dispatcher transitioned incident to {state}"
    if resolution_id:
        reason += f" using reviewed location {resolution_id}"
    record(
        row,
        actor,
        "incident_transitioned",
        correlation,
        reason,
        prior=previous,
        following=state,
        event="IncidentChanged",
    )
    if state == "under_review":
        generate_candidates(row, actor)
    return row
