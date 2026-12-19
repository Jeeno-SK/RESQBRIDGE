import logging
from uuid import UUID

from django.conf import settings
from django.db import DatabaseError
from django.urls import Resolver404, resolve

from apps.identity.selectors import visible_orgs
from apps.identity.sessions import current_user
from common.errors import api_error

from .policy import trusted_source, trusted_tls
from .rates import RateExceeded, apply_limits
from .services import SECURITY_OUTCOMES, record_security_event

logger = logging.getLogger("resqbridge.security")
SCOPED_ROLES = {
    "memberships": "admin",
    "membership": "admin",
    "account": "admin",
    "audit_events": "auditor",
    "security_events": "auditor",
    "report_attachment": "reporter",
    "location_observations": "dispatcher",
    "location_observation": "dispatcher",
    "location_resolutions": "dispatcher",
    "incidents": "dispatcher",
    "incident": "dispatcher",
    "incident_candidates": "dispatcher",
    "match_candidate": "dispatcher",
    "incident_links": "dispatcher",
    "incident_unlink": "dispatcher",
    "dispatch_queue": "dispatcher",
    "messages": "dispatcher",
    "resources": "dispatcher",
    "resource": "dispatcher",
    "resource_history": "dispatcher",
    "assignments": "dispatcher",
    "assignment": None,
    "message_retry": "dispatcher",
    "dispatch_timeline": "dispatcher",
    "dispatch_provenance": "dispatcher",
    "dispatch_decisions": "dispatcher",
}


class RequestProtection:
    def __init__(self, get_response):
        self.get_response = get_response

    def __call__(self, request):
        if not request.path_info.startswith("/api/v1/") or request.path_info in {
            "/api/v1/health/live/",
            "/api/v1/health/ready/",
        }:
            return self.get_response(request)
        if trusted_tls(request, settings.REQUEST_PROTECTION[2]):
            request.META["wsgi.url_scheme"] = "https"
        actor = org = None
        try:
            route = resolve(request.path_info).url_name or "unmatched"
        except Resolver404:
            route = "unmatched"
        method = (
            request.method
            if request.method in {"GET", "POST", "PATCH", "DELETE"}
            else "OTHER"
        )
        try:
            source = trusted_source(request, settings.REQUEST_PROTECTION[2])
            user = current_user(request, refresh=False)
            if user is not None:
                actor = user.pk
            if user is not None and route in SCOPED_ROLES:
                selected = request.headers.get("X-Organization-ID")
                memberships = visible_orgs(user, SCOPED_ROLES[route])
                if selected:
                    try:
                        org_id = UUID(selected)
                    except ValueError:
                        org_id = None
                    if org_id and memberships.filter(pk=org_id).exists():
                        org = org_id
                else:
                    scopes = list(memberships.values_list("pk", flat=True)[:2])
                    if len(scopes) == 1:
                        org = scopes[0]
            apply_limits(f"{route}:{method}", source, actor, org)
            body_size = int(request.META.get("CONTENT_LENGTH") or "0")
            if body_size < 0:
                raise ValueError
        except RateExceeded as error:
            response = api_error(
                request, 429, "rate_limited", "Request limit reached.", retryable=True
            )
            response["Retry-After"] = str(error.retry_after)
        except (KeyError, ValueError):
            response = api_error(request, 400, "invalid_source", "Invalid request.")
        except DatabaseError:
            logger.error(
                "request_protection_unavailable request_id=%s", request.request_id
            )
            response = api_error(
                request,
                503,
                "protection_unavailable",
                "Service unavailable.",
                retryable=True,
            )
            response["Retry-After"] = "3"
        else:
            limit = (
                settings.ATTACHMENT_REQUEST_BODY_LIMIT
                if (route, method) == ("report_attachment", "POST")
                else settings.API_REQUEST_BODY_LIMIT
            )
            if body_size > limit:
                response = api_error(
                    request, 413, "request_too_large", "Request body is too large."
                )
            else:
                response = self.get_response(request)
        if response.status_code in SECURITY_OUTCOMES:
            record_security_event(
                correlation_id=request.request_id,
                status=response.status_code,
                actor_id=actor,
                org_id=getattr(request, "audit_scope", org),
            )
        return response
