from apps.identity.selectors import check_access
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

from .models import Message
from .services import (
    MAX_ATTEMPTS,
    TEMPLATE,
    acknowledge_message,
    queue_message,
    retry_message,
    scoped_message,
)


def message_result(row):
    return summary(row, "state") | {"simulated": True}


def attempt_result(row):
    return {
        "id": str(row.pk),
        "created_at": row.created_at.isoformat(),
        "attempt": row.attempt,
        "outcome": row.outcome,
        "error_code": row.error_code,
        "simulated": True,
    }


def selected_scope(request):
    selected = request.headers.get("X-Organization-ID")
    return parse_id(selected) if selected else None


@endpoint(("POST",))
def messages(request, user):
    org = scope(request, user, role="dispatcher")
    values = body(
        request,
        {
            "incident_id": lambda value: isinstance(value, str),
            "decision_id": lambda value: isinstance(value, str),
            "recipient_id": lambda value: isinstance(value, str),
            "template": lambda value: value == TEMPLATE,
        },
        ("incident_id", "decision_id", "recipient_id", "template"),
    )
    row = queue_message(
        user,
        org,
        parse_id(values["incident_id"]),
        parse_id(values["decision_id"]),
        parse_id(values["recipient_id"]),
        values["template"],
        request.request_id,
    )
    return row_response(row, message_result(row), 201)


@endpoint(("GET",))
def message_attempts(request, user, identifier):
    row = scoped_message(user, identifier, selected_scope(request))
    request.audit_scope = row.org_id
    attempts = row.deliveryattempt_set.filter(org_id=row.org_id)
    acknowledgement = getattr(row, "messageacknowledgement", None)
    response = page(
        request,
        attempts,
        f"delivery:{row.org_id}:{user.pk}:{row.pk}",
        attempt_result,
        extra={
            "state": row.state,
            "retry_available": row.state == "failed"
            and check_access(user, row.org_id, "dispatcher")
            and row.recipient.state == "active"
            and row.recipient.user.is_active
            and attempts.count() < MAX_ATTEMPTS,
            "acknowledged_at": acknowledgement.created_at.isoformat()
            if acknowledgement
            else None,
        },
    )
    if not Message.objects.filter(pk=row.pk, version=row.version).exists():
        raise Rejected(409, "message_changed_during_read")
    response["ETag"] = f'"{row.version}"'
    return response


@endpoint(("POST",))
def message_retry(request, user, identifier):
    org = scope(request, user, role="dispatcher")
    row = retry_message(
        user, org, identifier, expected_version(request), request.request_id
    )
    request.audit_scope = row.org_id
    return row_response(row, message_result(row))


@endpoint(("POST",))
def message_acknowledge(request, user, identifier):
    row = acknowledge_message(
        user,
        identifier,
        expected_version(request),
        request.request_id,
        selected_scope(request),
    )
    request.audit_scope = row.org_id
    return row_response(row, message_result(row))
