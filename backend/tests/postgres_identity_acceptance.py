"""Run only in the isolated PostgreSQL test migration container."""

import os
from concurrent.futures import ThreadPoolExecutor
from unittest.mock import patch
from uuid import uuid4

import django

os.environ.setdefault("DJANGO_SETTINGS_MODULE", "config.settings")
django.setup()

from django.conf import settings  # noqa: E402
from django.core.management import CommandError, call_command  # noqa: E402
from django.db import DatabaseError, connection, connections, transaction  # noqa: E402

from apps.identity.models import (  # noqa: E402
    Enrollment,
    Membership,
    Organization,
    PlatformGrant,
    User,
)
from apps.identity.services import Rejected, change_account  # noqa: E402


def provision(action, actor, target, **options):
    with patch.dict(os.environ, {"RESQ_IDENTITY_OPERATORS": str(actor.pk)}):
        with patch(
            "apps.identity.management.commands.provision_identity.getpass",
            return_value="synthetic-operator-fixture",
        ):
            call_command(
                "provision_identity",
                action,
                operator=actor.pk,
                recipient=target.pk,
                **options,
            )


def run():
    assert settings.DB_IDENTITY == ("resq_test", "resq_test_migration")
    with connection.cursor() as cursor:
        cursor.execute(
            "SELECT to_regclass('auth_user'), to_regclass('django_session'), "
            "has_table_privilege('resq_test_runtime', 'identity_platform_grants', 'INSERT'), "
            "has_table_privilege('resq_test_runtime', 'identity_platform_grants', 'UPDATE'), "
            "has_table_privilege('resq_test_runtime', 'identity_enrollments', 'UPDATE'), "
            "has_table_privilege('resq_test_runtime', 'django_session', 'DELETE'), "
            "has_table_privilege('resq_test_runtime', 'django_migrations', 'UPDATE')"
        )
        assert cursor.fetchone() == (
            None,
            "django_session",
            False,
            False,
            False,
            True,
            False,
        )

    with transaction.atomic():
        token = str(uuid4())
        operator = User.objects.create_user(
            "operator-" + token, "synthetic-operator-fixture"
        )
        recipient = User.objects.create_user(
            "recipient-" + token, "synthetic-recipient-fixture"
        )
        org = Organization.objects.create(code=token, display_name="Synthetic")
        try:
            provision("grant", operator, operator)
        except CommandError:
            pass
        else:
            raise AssertionError("Self-grant allowed")
        provision("grant", operator, recipient)
        record = PlatformGrant.objects.get(user=recipient, revoked_at=None)
        assert record.provisioned_by_id == operator.pk and record.created_at
        provision("revoke", operator, recipient)
        record.refresh_from_db()
        assert record.revoked_by_id == operator.pk and record.revoked_at
        evidence = uuid4()
        with patch(
            "apps.identity.management.commands.provision_identity.emit",
            side_effect=DatabaseError("synthetic rollback"),
        ):
            try:
                provision(
                    "enroll",
                    operator,
                    recipient,
                    organization=org.pk,
                    evidence=evidence,
                    role="reporter",
                )
            except DatabaseError:
                pass
            else:
                raise AssertionError(
                    "Enrollment did not surface the injected persistence failure"
                )
        assert not Membership.objects.filter(user=recipient, org=org).exists()
        assert not Enrollment.objects.filter(evidence_id=evidence).exists()
        provision(
            "enroll",
            operator,
            recipient,
            organization=org.pk,
            evidence=evidence,
            role="reporter",
        )
        row = Enrollment.objects.select_related("membership").get(evidence_id=evidence)
        assert row.verified_by_id == operator.pk and row.verified_at
        assert row.membership.state == "pending" and row.membership.org_id == org.pk
        transaction.set_rollback(True)

    token = str(uuid4())
    org = Organization.objects.create(
        code=token, display_name="Concurrent synthetic organization"
    )
    users = [
        User.objects.create_user(f"concurrent-{index}-{token}", None)
        for index in range(2)
    ]
    for user in users:
        Membership.objects.create(org=org, user=user, role="admin", state="active")

    def deactivate(index):
        try:
            change_account(users[index], org.pk, users[index].pk, False, 1, uuid4())
            return 200
        except Rejected as error:
            return error.status
        finally:
            connections.close_all()

    try:
        with ThreadPoolExecutor(max_workers=2) as executor:
            assert sorted(executor.map(deactivate, (0, 1))) == [200, 409]
        assert (
            Membership.objects.filter(
                org=org, user__is_active=True, role="admin", state="active"
            ).count()
            == 1
        )
    finally:
        from apps.security_audit.models import AuditEvent
        from common.outbox.models import OutboxEvent

        AuditEvent.objects.filter(org=org).delete()
        OutboxEvent.objects.filter(
            event_type="AccountDeactivated", aggregate_id__in=[u.pk for u in users]
        ).delete()
        Membership.objects.filter(org=org).delete()
        User.objects.filter(pk__in=[u.pk for u in users]).delete()
        org.delete()
    print(
        "PASS: M01 PostgreSQL privilege, operator provenance, rollback and concurrent last administrator checks"
    )


if __name__ == "__main__":
    run()
