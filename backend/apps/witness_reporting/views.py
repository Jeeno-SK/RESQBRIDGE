from django.conf import settings
from django.http import JsonResponse
from django.utils.module_loading import import_string

from apps.identity.services import Rejected
from apps.identity.sessions import current_user
from apps.identity.views import body, endpoint, parse_id, scope

from .services import (
    append_addendum,
    attach_image,
    intake_scope,
    rotate_receipt,
    select_receipt,
    submit_report,
)
from .validation import proof_bytes, submission, text


def proof(request, name="X-Receipt-Proof"):
    if name not in request.headers:
        return None
    if not request.is_secure():
        raise Rejected(400, "secure_transport_required")
    return proof_bytes(request.headers.get(name))


def receipt_response(report, status=200):
    return JsonResponse(
        {"report_id": str(report.pk), "receipt_state": "server_received"}, status=status
    )


@endpoint(("POST",), public=("POST",))
def reports(request, user):
    actor = current_user(request)
    expected = request.headers.get("X-Report-Replay-Principal")
    submit = submit_report
    if expected is not None:
        if settings.OUTBOX_RELEASE_PROFILE not in {"m05", "stage3"}:
            raise Rejected(400, "offline_profile_required")
        if not request.is_secure():
            raise Rejected(400, "secure_transport_required")
        if expected != (str(actor.pk) if actor else "anonymous"):
            raise Rejected(401, "replay_authorization_required")
        if actor and not request.headers.get("X-Organization-ID"):
            raise Rejected(403, "scope_required")
        submit = import_string(settings.OFFLINE_REPORT_SUBMIT)
    org = scope(request, actor, role="reporter") if actor else intake_scope()
    request.audit_scope = org
    payload = submission(request)
    result = submit(org, actor, payload, proof(request), request.request_id)
    return receipt_response(result, 201)


@endpoint(("POST",), public=("POST",))
def receipt_access(request, user, identifier):
    result = select_receipt(identifier, current_user(request), proof(request))
    return receipt_response(result)


@endpoint(("POST",), public=("POST",))
def receipt_rotate(request, user, identifier):
    current = proof(request)
    replacement = proof(request, "X-New-Receipt-Proof")
    if replacement is None:
        raise Rejected(422, "replacement_proof_required")
    return receipt_response(
        rotate_receipt(identifier, current, replacement, request.request_id), 201
    )


@endpoint(("POST",), public=("POST",))
def addenda(request, user, identifier):
    values = body(
        request,
        {"correction": text, "operation_id": text},
        ("correction", "operation_id"),
    )
    row = append_addendum(
        identifier,
        current_user(request),
        proof(request),
        parse_id(values["operation_id"]),
        values["correction"].strip(),
        request.request_id,
    )
    return JsonResponse(
        {"id": str(row.pk), "created_at": row.created_at.isoformat()}, status=201
    )


@endpoint(("POST",))
def attachments(request, user, identifier):
    if not request.is_secure():
        raise Rejected(400, "secure_transport_required")
    org = scope(request, user, role="reporter")
    request.audit_scope = org
    report = select_receipt(identifier, user, None)
    if report.org_id != org:
        raise Rejected(404, "not_found")
    values = body(
        request,
        {"artifact": lambda value: isinstance(value, str), "media_type": text},
        ("artifact", "media_type"),
    )
    row = attach_image(
        report.pk,
        user,
        org,
        values["artifact"],
        values["media_type"],
        request.request_id,
    )
    return JsonResponse(
        {"id": str(row.pk), "created_at": row.created_at.isoformat()}, status=201
    )
