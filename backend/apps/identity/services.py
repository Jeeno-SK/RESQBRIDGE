from django.db import transaction

from common.audit import record_audit
from common.outbox.services import append_outbox

from .models import TRANSITIONS, Membership, Organization, PlatformGrant, User
from .selectors import check_access


class Rejected(Exception):
    def __init__(self, status, code):
        self.status = status
        self.code = code


def emit(row, request_id, *, account=False):
    append_outbox(
        event_type="AccountDeactivated" if account else "MembershipChanged",
        schema_version=1,
        aggregate_type="users" if account else "memberships",
        aggregate_id=row.pk,
        scope_org=None if account else row.org_id,
        correlation_id=request_id,
        payload={"account_id" if account else "membership_id": str(row.pk)},
    )


@transaction.atomic
def create_organization(user, code, display_name, request_id):
    session_version = user.version
    user = User.objects.select_for_update().get(pk=user.pk)
    if user.version != session_version:
        raise Rejected(401, "authentication_required")
    if (
        not user.is_active
        or not PlatformGrant.objects.filter(user=user, revoked_at__isnull=True).exists()
    ):
        raise Rejected(403, "forbidden")
    org = Organization.objects.create(code=code, display_name=display_name)
    membership = Membership.objects.create(
        org=org, user=user, role="admin", state="active"
    )
    emit(membership, request_id)
    bump_account_version(user)
    record_audit(
        action="organization_created",
        target_id=org.pk,
        actor_id=user.pk,
        org_id=org.pk,
        correlation_id=request_id,
    )
    return org, user


def lock_scope(actor, org):
    if (
        not Organization.objects.select_for_update()
        .filter(pk=org, state="active")
        .first()
    ):
        raise Rejected(404, "not_found")
    if not check_access(actor, org, "admin"):
        raise Rejected(403, "forbidden")


def bump_account_version(user):
    user.version += 1
    user.save(update_fields=["version"])


def check_version(row, version):
    if row.version != version:
        raise Rejected(412, "version_conflict")


def protect_last_admin(org, target):
    if (
        not Membership.objects.filter(
            org_id=org,
            role="admin",
            state="active",
            user__is_active=True,
        )
        .exclude(user_id=target)
        .exists()
    ):
        raise Rejected(409, "last_active_administrator")


@transaction.atomic
def change_membership(actor, org, identifier, changes, request_id, *, version=None):
    lock_scope(actor, org)
    if version is None:
        if (
            not Membership.objects.filter(org_id=org, user_id=identifier)
            .exclude(state="revoked")
            .exists()
        ):
            raise Rejected(404, "not_found")
        target = User.objects.select_for_update().get(pk=identifier)
        if target.pk == actor.pk or not target.is_active:
            raise Rejected(403, "forbidden")
        row = Membership.objects.create(org_id=org, user=target, role=changes["role"])
    else:
        row = Membership.objects.filter(org_id=org, pk=identifier).first()
        if row is None:
            raise Rejected(404, "not_found")
        target = User.objects.select_for_update().get(pk=row.user_id)
        check_version(row, version)
        state = changes.get("state", row.state)
        role = changes.get("role", row.role)
        if state == row.state and role == row.role:
            return row
        if target.pk == actor.pk and (role != row.role or state == "active"):
            raise Rejected(403, "forbidden")
        if row.state == "revoked" or (
            state != row.state and state not in TRANSITIONS[row.state]
        ):
            raise Rejected(409, "invalid_transition")
        if state == "active" and not target.is_active:
            raise Rejected(409, "inactive_account")
        if (
            target.is_active
            and row.role == "admin"
            and row.state == "active"
            and (state != "active" or role != "admin")
        ):
            protect_last_admin(org, target.pk)
        if row.state == "active" or state == "active":
            bump_account_version(target)
        row.state, row.role = state, role
        row.version += 1
        row.save(update_fields=["state", "role", "version"])
    emit(row, request_id)
    record_audit(
        action="membership_created" if version is None else "membership_changed",
        target_id=row.pk,
        actor_id=actor.pk,
        org_id=org,
        correlation_id=request_id,
    )
    row.user = target
    return row


@transaction.atomic
def change_account(actor, org, identifier, active, version, request_id):
    lock_scope(actor, org)
    if (
        not Membership.objects.filter(org_id=org, user_id=identifier)
        .exclude(state="revoked")
        .exists()
    ):
        raise Rejected(404, "not_found")
    user = User.objects.select_for_update().get(pk=identifier)
    if (
        Membership.objects.filter(user=user).exclude(org_id=org).exists()
        or PlatformGrant.objects.filter(user=user, revoked_at__isnull=True).exists()
    ):
        raise Rejected(403, "forbidden")
    check_version(user, version)
    if user.is_active == active:
        return user
    if (
        not active
        and Membership.objects.filter(
            user=user, org_id=org, role="admin", state="active"
        ).exists()
    ):
        protect_last_admin(org, user.pk)
    user.is_active = active
    user.version += 1
    user.save(update_fields=["is_active", "version"])
    if not active:
        emit(user, request_id, account=True)
    record_audit(
        action="account_activated" if active else "account_deactivated",
        target_id=user.pk,
        actor_id=actor.pk,
        org_id=org,
        correlation_id=request_id,
    )
    return user
