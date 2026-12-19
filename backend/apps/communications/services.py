from django.db import transaction

from apps.dispatch_center.selectors import select_decision_incident_state
from apps.identity.models import Membership, Organization
from apps.identity.selectors import check_access
from apps.identity.services import Rejected
from apps.incident_reconciliation.services import lock_scope, require_version
from common.audit import record_audit
from common.outbox.models import OutboxEvent
from common.outbox.services import append_outbox

from .models import DeliveryAttempt, Message, MessageAcknowledgement

TEMPLATE = "incident_review"
MAX_ATTEMPTS = 3
ELIGIBLE_STATES = ("under_review", "verified", "coordinating")


def audit(row, actor_id, action, correlation):
    record_audit(
        action=action,
        target_id=row.pk,
        actor_id=actor_id,
        org_id=row.org_id,
        correlation_id=correlation,
    )


def emit(row, correlation):
    append_outbox(
        event_type="MessageDeliveryChanged",
        schema_version=1,
        aggregate_type="messages",
        aggregate_id=row.pk,
        scope_org=row.org_id,
        correlation_id=correlation,
        payload={"message_id": str(row.pk), "delivery_state": row.state},
    )


def advance(row, state, correlation):
    row.state = state
    row.version += 1
    row.save(update_fields=["state", "version"])
    emit(row, correlation)


@transaction.atomic
def queue_message(
    actor, org, incident_id, decision_id, recipient_id, template, correlation
):
    lock_scope(actor, org)
    incident_state = select_decision_incident_state(
        actor, org, incident_id, decision_id
    )
    recipient = Membership.objects.filter(
        pk=recipient_id, org_id=org, state="active", user__is_active=True
    ).first()
    if incident_state is None or recipient is None:
        raise Rejected(404, "not_found")
    origin = OutboxEvent.objects.filter(
        aggregate_type="dispatch_decisions",
        aggregate_id=decision_id,
        event_type="DispatchDecisionRecorded",
        schema_version=1,
        scope_org=org,
    ).first()
    if origin is None:
        raise Rejected(409, "message_origin_unavailable")
    row = Message.objects.filter(source_event=origin, recipient=recipient).first()
    if row is not None:
        if (
            row.template != template
            or row.incident_id != incident_id
            or row.org_id != org
        ):
            raise Rejected(409, "message_origin_conflict")
        return row
    if incident_state not in ELIGIBLE_STATES:
        raise Rejected(409, "incident_ineligible")
    row = Message.objects.create(
        org_id=org,
        incident_id=incident_id,
        recipient=recipient,
        source_event=origin,
        template=template,
    )
    audit(row, actor.pk, "message_queued", correlation)
    emit(row, correlation)
    return row


def scoped_message(actor, identifier, org=None, *, lock=False, recipient_only=False):
    rows = Message.objects.filter(pk=identifier, org__state="active")
    if org is not None:
        rows = rows.filter(org_id=org)
    if lock:
        rows = rows.select_for_update(of=("self",))
    row = rows.select_related("recipient").first()
    if row is None or row.recipient.org_id != row.org_id:
        raise Rejected(404, "not_found")
    exact = (
        row.recipient.user_id == actor.pk
        and row.recipient.state == "active"
        and row.recipient.user.is_active
    )
    if not exact and (
        recipient_only or not check_access(actor, row.org_id, "dispatcher")
    ):
        raise Rejected(404, "not_found")
    return row


@transaction.atomic
def process_attempt(*, failure_id=None):
    row = (
        Message.objects.select_for_update(skip_locked=True, of=("self",))
        .filter(
            state__in=("queued", "sent"),
            org__state="active",
        )
        .order_by("created_at", "pk")
        .first()
    )
    if row is None:
        return False
    origin = (
        OutboxEvent.objects.filter(
            scope_org=row.org_id,
            aggregate_id=row.pk,
            event_type="MessageDeliveryChanged",
        )
        .order_by("-created_at", "-pk")
        .first()
    )
    if origin is None:
        raise RuntimeError("Message delivery event is missing.")
    correlation = origin.correlation_id
    if row.state == "queued":
        advance(row, "sent", correlation)
        audit(row, None, "message_sent", correlation)
        return True
    authorized = Membership.objects.filter(
        pk=row.recipient_id,
        org_id=row.org_id,
        state="active",
        user__is_active=True,
    ).exists()
    failed = row.pk == failure_id or not authorized
    state = "failed" if failed else "delivered"
    DeliveryAttempt.objects.create(
        org_id=row.org_id,
        message=row,
        attempt=row.deliveryattempt_set.count() + 1,
        outcome=state,
        error_code=("recipient_unavailable" if not authorized else "mock_failure")
        if failed
        else None,
    )
    advance(row, state, correlation)
    audit(row, None, "message_attempt_recorded", correlation)
    return True


@transaction.atomic
def retry_message(actor, org, identifier, version, correlation):
    lock_scope(actor, org)
    row = scoped_message(actor, identifier, org, lock=True)
    if (
        row.state == "queued"
        and row.version == version + 1
        and row.deliveryattempt_set.exists()
    ):
        return row
    require_version(row, version)
    if row.state != "failed" or row.deliveryattempt_set.count() >= MAX_ATTEMPTS:
        raise Rejected(409, "message_retry_unavailable")
    if row.recipient.state != "active" or not row.recipient.user.is_active:
        raise Rejected(409, "message_recipient_unavailable")
    advance(row, "queued", correlation)
    audit(row, actor.pk, "message_retried", correlation)
    return row


@transaction.atomic
def acknowledge_message(actor, identifier, version, correlation, org=None):
    if org is None:
        org = scoped_message(actor, identifier, recipient_only=True).org_id
    Organization.objects.select_for_update().filter(pk=org, state="active").first()
    row = scoped_message(actor, identifier, org, lock=True, recipient_only=True)
    if row.state == "acknowledged" and version in (row.version, row.version - 1):
        return row
    require_version(row, version)
    if row.state != "delivered":
        raise Rejected(409, "message_not_delivered")
    acknowledgement = MessageAcknowledgement.objects.create(
        org_id=row.org_id, actor=actor, message=row
    )
    advance(row, "acknowledged", correlation)
    audit(acknowledgement, actor.pk, "message_acknowledged", correlation)
    append_outbox(
        event_type="MessageAcknowledged",
        schema_version=1,
        aggregate_type="message_acknowledgements",
        aggregate_id=acknowledgement.pk,
        scope_org=row.org_id,
        correlation_id=correlation,
        payload={"message_acknowledgement_id": str(acknowledgement.pk)},
    )
    return row
