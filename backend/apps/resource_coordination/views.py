from django.conf import settings
from django.db.models import OuterRef, Subquery

from apps.identity.views import (
    body,
    endpoint,
    expected_version,
    page,
    parse_id,
    row_response,
    scope,
    summary,
)
from apps.witness_reporting.validation import text

from .models import ACTIVE, TRANSITIONS, Assignment, Resource
from .services import (
    DISPATCHER_ACTIONS,
    active_reservation,
    authorized_assignment,
    create_resource,
    propose_assignment,
    resource_in_scope,
    transition_assignment,
    update_resource,
)


def selected_scope(request):
    value = request.headers.get("X-Organization-ID")
    return parse_id(value) if value else None


def resource_result(row):
    reservation = (
        row.current_assignment
        if hasattr(row, "current_assignment")
        else active_reservation(row).values_list("pk", flat=True).first()
    )
    return summary(row, "code", "category", "state") | {
        "simulated": True,
        "available_for_reservation": row.state == "available" and reservation is None,
        "active_assignment_id": str(reservation) if reservation else None,
    }


def history_result(row):
    return {
        "id": str(row.pk),
        "created_at": row.created_at.isoformat(),
        "state": row.next_state,
        "version": row.sequence,
        "simulated": True,
        "actor_id": str(row.actor_id),
        "prior_state": row.prior_state,
        "reason": row.reason,
        "assignment_id": str(row.assignment_id) if row.assignment_id else None,
    }


def assignment_result(row):
    return summary(row, "state") | {"simulated": True}


@endpoint(("GET", "POST"))
def resources(request, user):
    org = scope(request, user, role="dispatcher")
    if request.method == "GET":
        rows = Resource.objects.filter(org_id=org).annotate(
            current_assignment=Subquery(
                Assignment.objects.filter(
                    resource_id=OuterRef("pk"), org_id=org, state__in=ACTIVE
                ).values("pk")[:1]
            )
        )
        return page(request, rows, f"resources:{org}:{user.pk}", resource_result)
    fields = body(
        request,
        {
            key: lambda value: text(value) and len(value) <= 120
            for key in ("code", "category")
        },
        ("code", "category"),
    )
    row = create_resource(
        user,
        org,
        fields["code"].strip(),
        fields["category"].strip(),
        request.request_id,
    )
    return row_response(row, resource_result(row), 201)


@endpoint(("PATCH",))
def resource(request, user, identifier):
    org = scope(request, user, role="dispatcher")
    fields = body(
        request, {"state": lambda value: value in ("available", "offline")}, ("state",)
    )
    row = update_resource(
        user,
        org,
        identifier,
        expected_version(request),
        fields["state"],
        request.request_id,
    )
    return row_response(row, resource_result(row))


@endpoint(("GET",))
def resource_history(request, user, identifier):
    org = scope(request, user, role="dispatcher")
    row = resource_in_scope(org, identifier)
    return page(
        request,
        row.resourcestatusevent_set.filter(org_id=org),
        f"resource-history:{org}:{user.pk}:{identifier}",
        history_result,
    )


@endpoint(("POST",))
def assignments(request, user):
    org = scope(request, user, role="dispatcher")
    keys = ("resource_id", "decision_id", "responder_id")
    values = body(
        request, dict.fromkeys(keys, lambda value: isinstance(value, str)), keys
    )
    row = propose_assignment(
        user, org, *(parse_id(values[key]) for key in keys), request.request_id
    )
    return row_response(row, assignment_result(row), 201)


@endpoint(("GET", "PATCH"))
def assignment(request, user, identifier):
    org = selected_scope(request)
    if request.method == "PATCH":
        fields = body(
            request,
            {
                "state": lambda value: (
                    isinstance(value, str)
                    and value in TRANSITIONS
                    and value != "proposed"
                )
            },
            ("state",),
        )
        row = transition_assignment(
            user,
            identifier,
            org,
            expected_version(request),
            fields["state"],
            request.request_id,
        )
        request.audit_scope = row.org_id
        return row_response(row, assignment_result(row))
    row, dispatcher, exact = authorized_assignment(user, identifier, org)
    request.audit_scope = row.org_id
    result = assignment_result(row) | {
        "resource_id": str(row.resource_id),
        "decision_id": str(row.decision_id),
        "accepted_by": str(row.accepted_by_id) if row.accepted_by_id else None,
        "accepted_at": row.accepted_at.isoformat() if row.accepted_at else None,
        "allowed_states": [
            state
            for state in TRANSITIONS[row.state]
            if (dispatcher if state in DISPATCHER_ACTIONS else exact)
        ],
        "history": [
            history_result(event)
            for event in row.resourcestatusevent_set.filter(org_id=row.org_id).order_by(
                "sequence"
            )
        ],
    }
    if (
        settings.OUTBOX_RELEASE_PROFILE in {"m09", "stage3"}
        and row.decision.incident.org_id == row.org_id
    ):
        result["incident_id"] = str(row.decision.incident_id)
    return row_response(row, result)
