from datetime import UTC

from django.utils.dateparse import parse_datetime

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
from apps.incident_reconciliation.selectors import reference, timestamp
from apps.incident_reconciliation.services import incident_in_scope
from apps.witness_reporting.validation import text

from .models import REVIEW_STATES, HazardObservation
from .services import record_hazard, review_hazard


def result(row):
    return summary(row, "source", "statement", "state") | {
        "incident_id": str(row.incident_id),
        "report_id": reference(row.report_id),
        "supersedes_id": reference(row.supersedes_id),
        "observed_at": timestamp(row.observed_at),
        "reviewed_at": timestamp(row.reviewed_at),
    }


@endpoint(("GET", "POST"))
def observations(request, user):
    org = scope(request, user, role="dispatcher")
    if request.method == "GET":
        identifier = request.GET.get("incident_id")
        rows = HazardObservation.objects.filter(org_id=org, incident__org_id=org)
        if identifier is not None:
            identifier = parse_id(identifier)
            incident_in_scope(org, identifier)
            rows = rows.filter(incident_id=identifier)
        return page(request, rows, f"hazards:{user.pk}:{org}:{identifier}", result)

    values = body(
        request,
        {
            "incident_id": lambda value: isinstance(value, str),
            "report_id": lambda value: isinstance(value, str),
            "supersedes_id": lambda value: isinstance(value, str),
            "observed_at": lambda value: isinstance(value, str) and len(value) <= 64,
            "source": lambda value: text(value) and len(value) <= 120,
            "statement": text,
        },
        ("incident_id", "observed_at", "source", "statement"),
    )
    try:
        instant = parse_datetime(values["observed_at"])
        if (
            instant is None
            or instant.utcoffset() is None
            or "T" not in values["observed_at"]
        ):
            raise ValueError
        values["observed_at"] = instant.astimezone(UTC)
    except (ValueError, OverflowError) as error:
        raise Rejected(422, "invalid_observed_at") from error
    identifier = parse_id(values.pop("incident_id"))
    for field in ("report_id", "supersedes_id"):
        if field in values:
            values[field] = parse_id(values[field])
    values["source"] = values["source"].strip()
    values["statement"] = values["statement"].strip()
    row = record_hazard(user, org, identifier, values, request.request_id)
    return row_response(row, result(row), 201)


@endpoint(("PATCH",))
def review(request, user, identifier):
    org = scope(request, user, role="dispatcher")
    version = expected_version(request)
    values = body(request, {"state": lambda value: value in REVIEW_STATES}, ("state",))
    row = review_hazard(
        user, org, identifier, version, values["state"], request.request_id
    )
    return row_response(row, result(row))
