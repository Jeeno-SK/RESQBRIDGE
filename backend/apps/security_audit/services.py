import logging
from uuid import NAMESPACE_URL, uuid5

from django.db import DatabaseError, transaction

from common.audit import AuditUnavailable

from .models import AuditEvent, SecurityEvent

logger = logging.getLogger("resqbridge.security")
BUSINESS_ACTIONS = {
    "resource_status_changed": "resources",
    "assignment_changed": "assignments",
    "message_queued": "messages",
    "message_retried": "messages",
    "message_sent": "messages",
    "message_attempt_recorded": "messages",
    "message_acknowledged": "message_acknowledgements",
    "report_received": "reports",
    "receipt_rotated": "reports",
    "report_addendum": "report_addenda",
    "report_attachment": "attachments",
    "location_observed": "location_observations",
    "location_reviewed": "location_resolutions",
    "dispatch_decision_recorded": "dispatch_decisions",
    "hazard_reported": "hazard_observations",
    "hazard_reviewed": "hazard_observations",
    "victim_recorded": "victims",
    "victim_observation_added": "victim_observations",
    "guidance_article_created": "guidance_articles",
    "guidance_version_drafted": "guidance_versions",
    "guidance_version_approved": "guidance_versions",
    "guidance_version_rejected": "guidance_versions",
    "guidance_version_published": "guidance_versions",
    "guidance_version_withdrawn": "guidance_versions",
    "incident_opened": "incidents",
    "incident_transitioned": "incidents",
    "candidate_reviewed": "match_candidates",
    "report_linked": "incident_reports",
    "report_unlinked": "incident_reports",
    "organization_created": "organizations",
    "membership_created": "memberships",
    "membership_changed": "memberships",
    "membership_enrolled": "memberships",
    "account_activated": "users",
    "account_deactivated": "users",
    "platform_grant_issued": "identity_platform_grants",
    "platform_grant_revoked": "identity_platform_grants",
}
SECURITY_OUTCOMES = {
    400: "invalid_request",
    401: "authentication_denied",
    403: "access_denied",
    404: "not_found",
    405: "method_denied",
    409: "conflict",
    412: "precondition_failed",
    413: "body_too_large",
    415: "media_type_denied",
    422: "validation_denied",
    428: "precondition_required",
    429: "rate_limited",
}


def record_audit(*, action, target_id, actor_id, org_id, correlation_id):
    if (
        not transaction.get_connection().in_atomic_block
        or action not in BUSINESS_ACTIONS
    ):
        raise AuditUnavailable("Mandatory audit event is invalid.")
    values = {
        "action": action,
        "target_type": BUSINESS_ACTIONS[action],
        "target_id": target_id,
        "actor_id": actor_id,
        "org_id": org_id,
        "correlation_id": correlation_id,
        "outcome": "committed",
        "metadata": {},
    }
    stable_id = uuid5(
        NAMESPACE_URL, f"resqbridge:audit:{correlation_id}:{action}:{target_id}"
    )
    try:
        event, created = AuditEvent.objects.get_or_create(pk=stable_id, defaults=values)
        if not created and any(
            str(getattr(event, field)) != str(value) for field, value in values.items()
        ):
            raise AuditUnavailable(
                "Mandatory audit event conflicts with existing evidence."
            )
        return event
    except DatabaseError as error:
        raise AuditUnavailable("Mandatory audit persistence failed.") from error


def record_security_event(*, correlation_id, status, actor_id=None, org_id=None):
    outcome = SECURITY_OUTCOMES[status]
    try:
        with transaction.atomic():
            SecurityEvent.objects.get_or_create(
                pk=uuid5(NAMESPACE_URL, f"resqbridge:security:{correlation_id}"),
                defaults={
                    "action": "request_denied",
                    "outcome": outcome,
                    "correlation_id": correlation_id,
                    "actor_id": actor_id,
                    "org_id": org_id,
                    "metadata": {},
                },
            )
    except DatabaseError:
        logger.error("security_event_persistence_failed request_id=%s", correlation_id)
