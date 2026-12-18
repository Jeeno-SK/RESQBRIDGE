from django.http import JsonResponse

from apps.identity.services import Rejected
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

from .models import Incident
from .policy import TRANSITIONS
from .selectors import candidate_result, select_incident
from .services import (
    incident_in_scope,
    link_report,
    open_incident,
    review_candidate,
    transition,
    unlink_report,
)


def incident_summary(row):
    return summary(row, "state")


@endpoint(("GET", "POST"))
def incidents(request, user):
    org = scope(request, user, role="dispatcher")
    if request.method == "GET":
        return page(
            request,
            Incident.objects.filter(org_id=org),
            f"incidents:{org}:{user.pk}",
            incident_summary,
        )
    values = body(request, {"resolution_id": text}, allow_empty=True)
    resolution = (
        parse_id(values["resolution_id"]) if "resolution_id" in values else None
    )
    row = open_incident(user, org, resolution, request.request_id)
    return row_response(row, incident_summary(row), 201)


@endpoint(("GET", "PATCH"))
def incident(request, user, identifier):
    org = scope(request, user, role="dispatcher")
    if request.method == "GET":
        result = select_incident(user, org, identifier)
        if result is None:
            raise Rejected(404, "not_found")
        response = JsonResponse(result)
        response["ETag"] = f'"{result["version"]}"'
        return response
    version = expected_version(request)
    values = body(
        request,
        {
            "state": lambda value: isinstance(value, str) and value in TRANSITIONS,
            "resolution_id": text,
        },
        ("state",),
    )
    resolution = (
        parse_id(values["resolution_id"]) if "resolution_id" in values else None
    )
    row = transition(
        user, org, identifier, version, values["state"], resolution, request.request_id
    )
    return row_response(row, incident_summary(row))


@endpoint(("GET",))
def candidates(request, user, identifier):
    org = scope(request, user, role="dispatcher")
    row = incident_in_scope(org, identifier)
    return page(
        request,
        row.matchcandidate_set.filter(org_id=org, report__org_id=org),
        f"matches:{org}:{identifier}:{user.pk}",
        candidate_result,
    )


@endpoint(("PATCH",))
def candidate(request, user, identifier):
    org = scope(request, user, role="dispatcher")
    version = expected_version(request)
    values = body(
        request, {"state": lambda value: value in ("accepted", "rejected")}, ("state",)
    )
    row = review_candidate(
        user, org, identifier, version, values["state"], request.request_id
    )
    return row_response(
        row, summary(row, "state") | {"reviewed_at": row.reviewed_at.isoformat()}
    )


@endpoint(("POST",))
def links(request, user, identifier):
    org = scope(request, user, role="dispatcher")
    values = body(request, {"report_id": text, "reason": text}, ("report_id", "reason"))
    row = link_report(
        user,
        org,
        identifier,
        parse_id(values["report_id"]),
        values["reason"].strip(),
        request.request_id,
    )
    return row_response(row, summary(row, "reason"), 201)


@endpoint(("POST",))
def unlink(request, user, identifier):
    org = scope(request, user, role="dispatcher")
    version = expected_version(request)
    values = body(request, {"unlink_reason": text}, ("unlink_reason",))
    row = unlink_report(
        user,
        org,
        identifier,
        version,
        values["unlink_reason"].strip(),
        request.request_id,
    )
    return row_response(row, summary(row) | {"reason": row.unlink_reason})
