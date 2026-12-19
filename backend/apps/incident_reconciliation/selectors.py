import json

from apps.identity.selectors import check_access
from apps.identity.services import Rejected
from apps.identity.views import summary
from apps.location_resolution.selectors import location, select_resolution
from apps.witness_reporting.selectors import select_review_report

from .models import Incident, ReportLink


def has_active_report_link(org, incident_id, report_id):
    return ReportLink.objects.filter(
        org_id=org,
        incident_id=incident_id,
        incident__org_id=org,
        report_id=report_id,
        report__org_id=org,
        unlinked_at__isnull=True,
    ).exists()


def incident_scope(identifier):
    """Return only the tenant reference for an owner's object authorization."""
    return (
        Incident.objects.filter(pk=identifier).values_list("org_id", flat=True).first()
    )


def reference(value):
    return None if value is None else str(value)


def timestamp(value):
    return None if value is None else value.isoformat()


def candidate_result(row):
    basis = json.loads(row.basis)
    return summary(row, "state", "method_version") | {
        "report_id": str(row.report_id),
        "reviewer_id": reference(row.reviewer_id),
        "reviewed_at": timestamp(row.reviewed_at),
        **basis,
    }


def link_result(row):
    return summary(row, "reason", "unlink_reason") | {
        "report_id": str(row.report_id),
        "linked_by": str(row.linked_by_id),
        "unlinked_by": reference(row.unlinked_by_id),
        "unlinked_at": timestamp(row.unlinked_at),
    }


def select_incident(actor, org, identifier):
    """Read the UIR and immutable owner references within dispatcher scope."""
    if not check_access(actor, org, "dispatcher"):
        return None
    rows = Incident.objects.filter(pk=identifier, org_id=org)
    for _ in range(3):
        incident = rows.first()
        if incident is None:
            return None
        result = incident_projection(actor, org, incident)
        if rows.filter(version=incident.version).exists():
            return result if check_access(actor, org, "dispatcher") else None
    raise Rejected(409, "incident_changed_during_read")


def incident_projection(actor, org, incident):
    links = []
    for link in incident.reportlink_set.filter(org_id=org, report__org_id=org).order_by(
        "created_at", "id"
    ):
        report = select_review_report(actor, org, link.report_id)
        if report is not None:
            links.append(
                link_result(link)
                | {
                    "provenance": location(
                        report["point"], report["accuracy_m"], report["source"]
                    )
                    | {
                        "observed_at": timestamp(report["observed_at"]),
                        "location_note": report["location_note"],
                        "hazards": report["hazards"],
                        "victim_estimate": report["victim_estimate"],
                    }
                }
            )
    history = [
        {
            "id": str(event.pk),
            "created_at": timestamp(event.created_at),
            "sequence": event.sequence,
            "event_type": event.event_type,
            "actor_id": str(event.actor_id),
            "link_id": reference(event.link_id),
            "prior_state": event.prior_state,
            "next_state": event.next_state,
            "rationale": event.rationale,
        }
        for event in incident.incidentevent_set.filter(org_id=org).order_by("sequence")
    ]
    reviews = incident.matchcandidate_set.filter(
        org_id=org, report__org_id=org
    ).exclude(state="pending")
    return summary(incident, "state") | {
        "opened_by": str(incident.opened_by_id),
        "resolution": select_resolution(actor, org, incident.resolution_id)
        if incident.resolution_id
        else None,
        "report_links": links,
        "history": history,
        "reconciliation_history": [
            candidate_result(row) for row in reviews.order_by("reviewed_at", "id")
        ],
    }
