import re
from hashlib import sha256

from django.db.models import Count, TextField, Value
from django.db.models.functions import Cast, Replace
from django.http import JsonResponse

from apps.identity.services import Rejected
from apps.identity.views import (
    body,
    endpoint,
    expected_version,
    page,
    parse_id,
    scope,
    summary,
)
from apps.incident_reconciliation.models import Incident
from apps.incident_reconciliation.policy import TRANSITIONS
from apps.incident_reconciliation.selectors import select_incident
from apps.witness_reporting.validation import text

from .models import DispatchDecision
from .services import record_decision


def decision_result(row):
    return {
        "id": str(row.pk),
        "created_at": row.created_at.isoformat(),
        "actor_id": str(row.actor_id),
        "decision": row.decision,
        "rationale": row.rationale,
        "simulated": True,
    }


@endpoint(("GET",))
def queue(request, user):
    org = scope(request, user, role="dispatcher")
    query = request.GET.get("q", "").strip()
    search_id = query.replace("-", "")
    state = request.GET.get("state", "")
    sort = request.GET.get("sort", "newest")
    if (
        len(query) > 120
        or (query and not re.fullmatch(r"[0-9a-fA-F]{1,32}", search_id))
        or (state and state not in TRANSITIONS)
        or sort not in ("newest", "oldest")
    ):
        raise Rejected(400, "invalid_queue_filter")
    incidents = Incident.objects.filter(org_id=org)
    if state:
        incidents = incidents.filter(state=state)
    if query:
        incidents = incidents.alias(
            searchable_id=Replace(
                Cast("pk", TextField()), Value("-"), Value(""), output_field=TextField()
            )
        ).filter(searchable_id__icontains=search_id)
    counts = {
        state: count
        for state, count in (
            Incident.objects.filter(org_id=org)
            .values_list("state")
            .annotate(count=Count("id"))
            .order_by("state")
        )
    }
    filter_key = sha256(repr((query, state, sort)).encode()).hexdigest()
    return page(
        request,
        incidents,
        f"dispatch:{org}:{user.pk}:{filter_key}",
        lambda row: summary(row, "state"),
        descending=sort == "newest",
        extra={"counts": counts},
    )


def detail(user, org, identifier):
    incident = select_incident(user, org, identifier)
    if incident is None:
        raise Rejected(404, "not_found")
    return incident


@endpoint(("GET",))
def timeline(request, user, identifier):
    org = scope(request, user, role="dispatcher")
    incident = detail(user, org, identifier)
    decisions = DispatchDecision.objects.filter(
        org_id=org, incident_id=identifier
    ).order_by("created_at", "id")
    return JsonResponse(
        {
            "history": incident["history"],
            "decisions": [decision_result(row) for row in decisions],
        }
    )


@endpoint(("GET",))
def provenance(request, user, identifier):
    org = scope(request, user, role="dispatcher")
    incident = detail(user, org, identifier)
    return JsonResponse(
        {
            key: incident[key]
            for key in ("resolution", "report_links", "reconciliation_history")
        }
    )


@endpoint(("POST",))
def decisions(request, user, identifier):
    org = scope(request, user, role="dispatcher")
    version = expected_version(request)
    values = body(
        request,
        {
            "decision": lambda value: text(value) and len(value) <= 120,
            "rationale": text,
            "operation_id": lambda value: isinstance(value, str),
        },
        ("decision", "rationale", "operation_id"),
    )
    result = record_decision(
        user,
        org,
        identifier,
        version,
        parse_id(values["operation_id"]),
        values["decision"],
        values["rationale"],
        request.request_id,
    )
    return JsonResponse(decision_result(result), status=201)
