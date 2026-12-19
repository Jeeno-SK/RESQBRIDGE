import os
from getpass import getpass
from uuid import UUID, uuid4

from django.conf import settings
from django.contrib.auth.hashers import check_password
from django.core.management import BaseCommand, CommandError
from django.db import connection, transaction
from django.utils import timezone

from common.audit import AuditUnavailable, record_audit
from common.simulation import verify_database_identity

from ...models import ROLES, Enrollment, Membership, Organization, PlatformGrant, User
from ...services import bump_account_version, emit


def audit_provisioning(**event):
    try:
        record_audit(**event)
    except AuditUnavailable:
        raise CommandError("Mandatory audit recording unavailable.") from None


class Command(BaseCommand):
    help = "Provision verified tenant enrollment or issue/revoke an explicit platform grant."

    def add_arguments(self, parser):
        parser.add_argument("action", choices=["enroll", "grant", "revoke"])
        parser.add_argument("--operator", type=UUID, required=True)
        parser.add_argument("--recipient", type=UUID, required=True)
        parser.add_argument("--organization", type=UUID)
        parser.add_argument("--evidence", type=UUID)
        parser.add_argument("--role", choices=ROLES)

    @transaction.atomic
    def handle(
        self,
        *args,
        action,
        operator,
        recipient,
        organization,
        evidence,
        role,
        **options,
    ):
        authorized = os.environ.get("RESQ_IDENTITY_OPERATORS", "").split(",")
        if (
            connection.vendor != "postgresql"
            or os.environ.get("RESQ_DB_PURPOSE") != "migration"
            or str(operator) not in {item.strip() for item in authorized}
        ):
            raise CommandError(
                "An authorized identity operator and migration role are required."
            )
        with connection.cursor() as cursor:
            verify_database_identity(cursor, settings.DB_IDENTITY)
        if action != "revoke" and operator == recipient:
            raise CommandError("An operator cannot provision their own access.")
        actor = User.objects.filter(pk=operator, is_active=True).first()
        if actor is None or not check_password(
            getpass("Operator password: "), actor.password
        ):
            raise CommandError("Operator authentication failed.")
        if action == "enroll":
            if None in (organization, evidence, role):
                raise CommandError(
                    "Enrollment requires an organization, role and verified evidence ID."
                )
            org = (
                Organization.objects.select_for_update()
                .filter(pk=organization, state="active")
                .first()
            )
            if org is None:
                raise CommandError("The organization must be active.")
        elif any(value is not None for value in (organization, evidence, role)):
            raise CommandError("Enrollment parameters apply only to enrollment.")
        users = (
            User.objects.select_for_update()
            .filter(pk__in=[operator, recipient])
            .order_by("pk")
        )
        locked = {user.pk: user for user in users}
        target = locked.get(recipient)
        current_actor = locked.get(operator)
        if (
            current_actor is None
            or not current_actor.is_active
            or current_actor.password != actor.password
            or target is None
            or (action != "revoke" and not target.is_active)
        ):
            raise CommandError(
                "An active operator and eligible recipient are required."
            )
        if action == "enroll":
            if Membership.objects.filter(org=org, user=target).exists():
                raise CommandError(
                    "The recipient already has a membership record in this organization."
                )
            membership = Membership.objects.create(org=org, user=target, role=role)
            Enrollment.objects.create(
                membership=membership, verified_by=actor, evidence_id=evidence
            )
            correlation_id = uuid4()
            emit(membership, correlation_id)
            audit_provisioning(
                action="membership_enrolled",
                target_id=membership.pk,
                actor_id=actor.pk,
                org_id=org.pk,
                correlation_id=correlation_id,
            )
        else:
            grant = PlatformGrant.objects.filter(
                user=target, revoked_at__isnull=True
            ).first()
            if action == "grant":
                if grant:
                    raise CommandError(
                        "The recipient already holds an active platform grant."
                    )
                grant = PlatformGrant.objects.create(user=target, provisioned_by=actor)
            else:
                if grant is None:
                    raise CommandError("The recipient has no active platform grant.")
                grant.revoked_at = timezone.now()
                grant.revoked_by = actor
                grant.version += 1
                grant.save(update_fields=["revoked_at", "revoked_by", "version"])
            bump_account_version(target)
            audit_provisioning(
                action="platform_grant_issued"
                if action == "grant"
                else "platform_grant_revoked",
                target_id=grant.pk,
                actor_id=actor.pk,
                org_id=None,
                correlation_id=uuid4(),
            )
        self.stdout.write("Identity provisioning recorded.")
