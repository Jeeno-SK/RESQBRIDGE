from datetime import UTC

from django.http import JsonResponse
from django.utils.dateparse import parse_datetime

from apps.identity.services import Rejected
from apps.identity.views import body, endpoint, page, parse_id
from apps.identity.views import text as alias_text
from apps.witness_reporting.validation import text

from .models import Victim
from .permissions import authorize_incident
from .selectors import select_history, select_victim
from .services import append_observation, register_victim


def requested_org(request):
    value = request.headers.get("X-Organization-ID")
    return parse_id(value) if value else None


def victim_result(row):
    return {
        "id": str(row.pk),
        "incident_id": str(row.incident_id),
        "alias": row.alias,
        "created_at": row.created_at.isoformat(),
    }


def observation_result(row):
    return {
        "id": str(row.pk),
        "victim_id": str(row.victim_id),
        "observer_id": str(row.observer_id),
        "created_at": row.created_at.isoformat(),
        "observed_at": row.observed_at.isoformat(),
        "observation": row.observation,
    }


@endpoint(("GET", "POST"))
def victims(request, user):
    scope = requested_org(request)
    if request.method == "GET":
        incident = authorize_incident(
            user, parse_id(request.GET.get("incident_id")), scope
        )
        request.audit_scope = incident.org_id
        rows = Victim.objects.filter(incident=incident, org_id=incident.org_id)
        return page(
            request,
            rows,
            f"victims:{user.pk}:{incident.org_id}:{incident.pk}",
            victim_result,
        )
    values = body(
        request,
        {
            "incident_id": lambda value: isinstance(value, str),
            "alias": alias_text,
        },
        ("incident_id", "alias"),
    )
    row = register_victim(
        user,
        parse_id(values["incident_id"]),
        values["alias"].strip(),
        scope,
        request.request_id,
    )
    request.audit_scope = row.org_id
    return JsonResponse(victim_result(row), status=201)


@endpoint(("GET",))
def victim(request, user, identifier):
    row = select_victim(user, identifier, requested_org(request))
    request.audit_scope = row.org_id
    return JsonResponse(victim_result(row))


@endpoint(("GET", "POST"))
def observations(request, user, identifier):
    scope = requested_org(request)
    if request.method == "GET":
        row, history = select_history(user, identifier, scope)
        request.audit_scope = row.org_id
        return page(
            request,
            history,
            f"victim-history:{user.pk}:{row.org_id}:{row.pk}",
            observation_result,
        )
    values = body(
        request,
        {
            "incident_id": lambda value: isinstance(value, str),
            "observed_at": lambda value: isinstance(value, str) and len(value) <= 64,
            "observation": text,
        },
        ("incident_id", "observed_at", "observation"),
    )
    try:
        instant = parse_datetime(values["observed_at"])
        if (
            instant is None
            or instant.utcoffset() is None
            or "T" not in values["observed_at"]
        ):
            raise ValueError
        instant = instant.astimezone(UTC)
    except (ValueError, OverflowError) as error:
        raise Rejected(422, "invalid_observed_at") from error
    row = append_observation(
        user,
        identifier,
        parse_id(values["incident_id"]),
        instant,
        values["observation"].strip(),
        scope,
        request.request_id,
    )
    request.audit_scope = row.org_id
    return JsonResponse(observation_result(row), status=201)
