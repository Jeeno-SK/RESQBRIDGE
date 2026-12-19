import json
import re
from functools import wraps
from uuid import UUID

from django.contrib.auth import logout
from django.core import signing
from django.core.exceptions import RequestDataTooBig
from django.db import IntegrityError
from django.db.models import Q
from django.http import HttpResponse, JsonResponse
from django.middleware.csrf import get_token
from django.utils.dateparse import parse_datetime

from common.audit import AuditUnavailable
from common.errors import api_error

from .models import ROLES, TRANSITIONS, Membership, PlatformGrant
from .selectors import check_access, visible_orgs
from .services import (
    Rejected,
    change_account,
    change_membership,
    create_organization,
)
from .sessions import authenticate_session, current_user, rotate_after_privilege_change


def endpoint(methods, public=()):
    def decorate(view):
        @wraps(view)
        def dispatch(request, **kwargs):
            if request.method not in methods:
                response = api_error(
                    request, 405, "method_not_allowed", "Method not allowed."
                )
                response["Allow"] = ", ".join(methods)
                return response
            try:
                user = None
                if request.method not in public:
                    user = current_user(request)
                    if user is None:
                        raise Rejected(401, "authentication_required")
                return view(request, user, **kwargs)
            except Rejected as error:
                return api_error(
                    request,
                    error.status,
                    error.code,
                    {
                        401: "Sign in to continue.",
                        403: "Access denied.",
                        404: "Resource not found.",
                        412: "Reload and review the current version.",
                        428: "A current version is required.",
                    }.get(error.status, "Request could not be completed."),
                )
            except RequestDataTooBig:
                return api_error(
                    request, 413, "request_too_large", "Request body is too large."
                )
            except AuditUnavailable:
                return api_error(
                    request, 503, "audit_unavailable", "Service unavailable."
                )
            except IntegrityError:
                return api_error(
                    request, 409, "conflict", "The record conflicts with existing data."
                )

        return dispatch

    return decorate


def parse_id(value):
    try:
        return UUID(value)
    except (ValueError, TypeError, AttributeError) as error:
        raise Rejected(422, "invalid_identifier") from error


def body(request, fields, required=(), *, parse_float=float, allow_empty=False):
    if request.content_type != "application/json":
        raise Rejected(415, "unsupported_media_type")
    try:
        values = json.loads(request.body, parse_float=parse_float)
    except (UnicodeError, ValueError, RecursionError) as error:
        raise Rejected(400, "invalid_json") from error
    if (
        not isinstance(values, dict)
        or (not values and not allow_empty)
        or values.keys() - fields.keys()
    ):
        raise Rejected(422, "invalid_fields")
    if set(required) - values.keys():
        raise Rejected(422, "missing_fields")
    for key, value in values.items():
        if not fields[key](value):
            raise Rejected(422, "invalid_field")
    return values


def text(value):
    return (
        isinstance(value, str)
        and bool(value.strip())
        and len(value) <= 120
        and all(ord(char) >= 32 and not 0xD800 <= ord(char) <= 0xDFFF for char in value)
    )


def expected_version(request):
    header = request.headers.get("If-Match")
    if header is None:
        raise Rejected(428, "version_required")
    if not re.fullmatch(r'"[0-9]{1,10}"', header):
        raise Rejected(400, "invalid_version")
    return int(header[1:-1])


def row_response(row, result, status=200):
    response = JsonResponse(result, status=status)
    response["ETag"] = f'"{row.version}"'
    return response


def summary(row, *fields):
    return {
        "id": str(row.pk),
        "created_at": row.created_at.isoformat(),
        "version": row.version,
        **{field: getattr(row, field) for field in fields},
    }


def membership_summary(row):
    result = summary(row, "role", "state")
    result["user_id"] = str(row.user_id)
    exclusive = not row.user.membership_set.exclude(org_id=row.org_id).exists()
    protected = PlatformGrant.objects.filter(
        user_id=row.user_id, revoked_at__isnull=True
    ).exists()
    associated = (
        row.user.membership_set.filter(org_id=row.org_id)
        .exclude(state="revoked")
        .exists()
    )
    if exclusive and associated and not protected:
        result["account_version"] = row.user.version
        result["account_active"] = row.user.is_active
    return result


def page(request, queryset, identity, serialize, *, descending=False, extra=None):
    comparison = "lt" if descending else "gt"
    prefix = "-" if descending else ""
    try:
        limit = int(request.GET.get("limit", "25"))
        if not 1 <= limit <= 100:
            raise ValueError
        cursor = request.GET.get("cursor")
        if cursor is not None:
            if len(cursor) > 512:
                raise ValueError
            scope, stamp, identifier = signing.loads(
                cursor, salt="identity-cursor", max_age=28800
            )
            if scope != identity:
                raise ValueError
            timestamp = parse_datetime(stamp)
            if timestamp is None:
                raise ValueError
            queryset = queryset.filter(
                Q(**{f"created_at__{comparison}": timestamp})
                | Q(created_at=timestamp, **{f"pk__{comparison}": UUID(identifier)})
            )
    except (ValueError, TypeError, signing.BadSignature) as error:
        raise Rejected(400, "invalid_pagination") from error
    rows = list(queryset.order_by(f"{prefix}created_at", f"{prefix}pk")[: limit + 1])
    next_cursor = None
    if len(rows) > limit:
        rows.pop()
        last = rows[-1]
        next_cursor = signing.dumps(
            [identity, last.created_at.isoformat(), str(last.pk)],
            salt="identity-cursor",
        )
    return JsonResponse(
        {
            "items": [serialize(row) for row in rows],
            "next_cursor": next_cursor,
            **(extra or {}),
        }
    )


def scope(request, user, *, role="admin"):
    selected = request.headers.get("X-Organization-ID")
    if selected:
        org = parse_id(selected)
        if not check_access(user, org, role):
            raise Rejected(403, "forbidden")
        request.audit_scope = org
        return org
    organization_ids = list(visible_orgs(user, role).values_list("pk", flat=True)[:2])
    if len(organization_ids) != 1:
        raise Rejected(403, "scope_required")
    request.audit_scope = organization_ids[0]
    return organization_ids[0]


@endpoint(("GET",), public=("GET",))
def csrf(request, user):
    return JsonResponse({"csrf_token": get_token(request)})


@endpoint(("GET", "POST", "DELETE"), public=("POST",))
def session(request, user):
    if request.method == "POST":
        values = body(request, {"login": text, "password": text}, ("login", "password"))
        user = authenticate_session(request, values["login"], values["password"])
        if user is None:
            logout(request)
            raise Rejected(401, "invalid_credentials")
    if request.method == "DELETE":
        logout(request)
        return HttpResponse(status=204)
    result = {
        "user_id": str(user.pk),
        "audit_organizations": [
            str(org)
            for org in visible_orgs(user, "auditor").values_list("pk", flat=True)
        ],
        "can_create_organization": PlatformGrant.objects.filter(
            user=user,
            revoked_at__isnull=True,
        ).exists(),
    }
    first_two = list(visible_orgs(user).values_list("pk", flat=True)[:2])
    if len(first_two) == 1:
        result["organization_id"] = str(first_two[0])
    return JsonResponse(result)


@endpoint(("GET", "POST"))
def organizations(request, user):
    if request.method == "POST":
        values = body(
            request, {"code": text, "display_name": text}, ("code", "display_name")
        )
        code = values["code"].strip().casefold()
        if len(code) > 120:
            raise Rejected(422, "invalid_code")
        result, updated_user = create_organization(
            user, code, values["display_name"].strip(), request.request_id
        )
        rotate_after_privilege_change(request, updated_user)
        return row_response(result, summary(result, "code", "state"), 201)
    rows = visible_orgs(user, "admin")
    if not rows.exists():
        raise Rejected(403, "forbidden")
    return page(
        request,
        rows,
        f"organizations:{user.pk}",
        lambda row: summary(row, "code", "state"),
    )


@endpoint(("GET", "POST"))
def memberships(request, user):
    org = scope(request, user)
    if request.method == "POST":
        values = body(
            request,
            {"user_id": text, "role": lambda value: value in ROLES},
            ("user_id", "role"),
        )
        result = change_membership(
            user, org, parse_id(values["user_id"]), values, request.request_id
        )
        return row_response(result, membership_summary(result), 201)
    rows = Membership.objects.filter(org_id=org).select_related("user")
    return page(request, rows, f"memberships:{user.pk}:{org}", membership_summary)


@endpoint(("PATCH",))
def membership(request, user, identifier):
    org = scope(request, user)
    version = expected_version(request)
    values = body(
        request,
        {
            "role": lambda value: value in ROLES,
            "state": lambda value: isinstance(value, str) and value in TRANSITIONS,
        },
    )
    result = change_membership(
        user, org, identifier, values, request.request_id, version=version
    )
    if result.user_id == user.pk and result.user.version != user.version:
        rotate_after_privilege_change(request, result.user)
    return row_response(result, membership_summary(result))


@endpoint(("PATCH",))
def account(request, user, identifier):
    org = scope(request, user)
    version = expected_version(request)
    values = body(
        request, {"is_active": lambda value: isinstance(value, bool)}, ("is_active",)
    )
    result = change_account(
        user, org, identifier, values["is_active"], version, request.request_id
    )
    return row_response(result, summary(result, "is_active"))
