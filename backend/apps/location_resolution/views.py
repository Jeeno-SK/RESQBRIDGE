from decimal import Decimal, InvalidOperation

from django.http import JsonResponse

from apps.identity.services import Rejected
from apps.identity.views import body, endpoint, parse_id, scope
from apps.witness_reporting.validation import text

from .selectors import observation_result, resolution_result, select_observation
from .services import SOURCES, normalize_observation, resolve_location, valid_accuracy


def point(value):
    return (
        isinstance(value, list)
        and len(value) == 2
        and all(
            type(coordinate) in (int, Decimal) and -bound <= coordinate <= bound
            for coordinate, bound in zip(value, (180, 90), strict=True)
        )
    )


def decimal_value(value):
    try:
        return Decimal(value)
    except InvalidOperation as error:
        raise ValueError("Invalid numeric value") from error


POSITION = {"point": point, "accuracy_m": valid_accuracy}


@endpoint(("POST",))
def observations(request, user):
    org_id = scope(request, user, role="dispatcher")
    values = body(
        request,
        POSITION
        | {"report_id": text, "source": lambda value: value in SOURCES, "note": text},
        ("report_id", "source"),
        parse_float=decimal_value,
    )
    row = normalize_observation(
        user, org_id, parse_id(values["report_id"]), values, request.request_id
    )
    return JsonResponse(observation_result(row), status=201)


@endpoint(("GET",))
def observation(request, user, identifier):
    org_id = scope(request, user, role="dispatcher")
    result = select_observation(user, org_id, identifier)
    if result is None:
        raise Rejected(404, "not_found")
    return JsonResponse(result)


@endpoint(("POST",))
def resolutions(request, user, identifier):
    org_id = scope(request, user, role="dispatcher")
    values = body(
        request,
        POSITION | {"rationale": text},
        ("rationale",),
        parse_float=decimal_value,
    )
    row = resolve_location(user, org_id, identifier, values, request.request_id)
    return JsonResponse(resolution_result(row, row.observation), status=201)
