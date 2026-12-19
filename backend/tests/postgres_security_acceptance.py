"""Exercise the M02 PostgreSQL migration, access and concurrency gates."""

import os
import sys
from concurrent.futures import ThreadPoolExecutor
from uuid import uuid4

import django

os.environ.setdefault("DJANGO_SETTINGS_MODULE", "config.settings")
django.setup()

from django.conf import settings  # noqa: E402
from django.core.management import call_command  # noqa: E402
from django.db import IntegrityError, connection, connections, transaction  # noqa: E402
from django.db.migrations.executor import MigrationExecutor  # noqa: E402
from django.test import override_settings  # noqa: E402

from apps.identity.models import Membership, Organization, User  # noqa: E402
from apps.security_audit.models import AuditEvent, SecurityEvent  # noqa: E402
from apps.security_audit.policy import load_policy  # noqa: E402
from apps.security_audit.rates import RateExceeded, apply_limits  # noqa: E402
from common.audit import record_audit  # noqa: E402
from common.outbox.services import append_outbox  # noqa: E402


def migrate(mode):
    assert settings.DB_IDENTITY == ("resq_test", "resq_test_migration")
    tables = connection.introspection.table_names()
    assert "users" not in tables and "audit_events" not in tables
    previous = None
    if mode == "upgrade":
        call_command("bootstrap_m01", verbosity=0)
        assert "audit_events" not in connection.introspection.table_names()
        previous = User.objects.create_user("m01-fixture-" + uuid4().hex, None)
        org = Organization.objects.create(
            code=uuid4().hex, display_name="Upgrade fixture"
        )
        membership = Membership.objects.create(
            org=org, user=previous, role="admin", state="active"
        )
        with transaction.atomic():
            outbox = append_outbox(
                event_type="MembershipChanged",
                schema_version=1,
                aggregate_type="memberships",
                aggregate_id=membership.pk,
                correlation_id=uuid4(),
                scope_org=org.pk,
                payload={"membership_id": str(membership.pk)},
            )
    call_command("bootstrap_m02", verbosity=0)
    call_command("bootstrap_m02", verbosity=0)
    executor = MigrationExecutor(connection)
    targets = [
        node
        for app in sorted(executor.loader.migrated_apps)
        if app
        not in {
            "witness_reporting",
            "location_resolution",
            "incident_reconciliation",
            "dispatch_center",
            "communications",
            "resource_coordination",
        }
        for node in executor.loader.graph.leaf_nodes(app)
    ]
    assert not executor.migration_plan(targets)
    if previous:
        assert User.objects.filter(id=previous.pk, login=previous.login).exists()
        assert Membership.objects.filter(
            pk=membership.pk, user=previous, org=org, state="active"
        ).exists()
        outbox.refresh_from_db()
        assert outbox.payload == {"membership_id": str(membership.pk)}
        # Delete through the M02 schema graph while M03 tables are absent.
        historical = executor.loader.project_state(targets).apps
        historical.get_model("outbox", "OutboxEvent").objects.filter(
            pk=outbox.pk
        ).delete()
        historical.get_model("identity", "Membership").objects.filter(
            pk=membership.pk
        ).delete()
        historical.get_model("identity", "Organization").objects.filter(
            pk=org.pk
        ).delete()
        historical.get_model("identity", "User").objects.filter(pk=previous.pk).delete()
    assert "auth_user" not in connection.introspection.table_names()


def evidence_checks():
    role = "resq_test_runtime"
    with connection.cursor() as cursor:
        for table in ("audit_events", "security_events"):
            for privilege, permitted in (
                ("SELECT", True),
                ("INSERT", True),
                ("UPDATE", False),
                ("DELETE", False),
                ("TRUNCATE", False),
            ):
                cursor.execute(
                    "SELECT has_table_privilege(%s, %s, %s)", [role, table, privilege]
                )
                assert cursor.fetchone() == (permitted,)

    with transaction.atomic():
        org = Organization.objects.create(
            code=uuid4().hex, display_name="M02 synthetic"
        )
        user = User.objects.create_user("m02-fixture-" + uuid4().hex, None)
        event = record_audit(
            action="organization_created",
            target_id=org.pk,
            actor_id=user.pk,
            org_id=org.pk,
            correlation_id=uuid4(),
        )
        assert AuditEvent.objects.get(pk=event.pk).metadata == {}
        security = SecurityEvent.objects.create(
            action="request_denied",
            outcome="access_denied",
            metadata={},
            correlation_id=uuid4(),
            org=org,
            actor=user,
        )
        assert security.correlation_id
        common_invalid = (
            {"id": None},
            {"action": " "},
            {"action": None},
            {"created_at": None},
            {"outcome": None},
            {"outcome": " "},
            {"metadata": None},
            {"metadata": ["synthetic-marker"]},
            {"correlation_id": None},
            {"actor_id": uuid4()},
            {"org_id": uuid4()},
        )
        for event_row, extra_invalid in (
            (event, ({"target_type": None}, {"target_type": " "}, {"target_id": None})),
            (security, ({"target_type": " "},)),
        ):
            model = type(event_row)
            duplicate = {
                field.attname: getattr(event_row, field.attname)
                for field in model._meta.fields
            }
            try:
                with transaction.atomic():
                    model.objects.create(**duplicate)
            except IntegrityError:
                pass
            else:
                raise AssertionError("Duplicate evidence identifier accepted")
            for changes in (*common_invalid, *extra_invalid):
                try:
                    with transaction.atomic():
                        type(event_row).objects.filter(pk=event_row.pk).update(
                            **changes
                        )
                        with connection.cursor() as cursor:
                            cursor.execute("SET CONSTRAINTS ALL IMMEDIATE")
                except IntegrityError:
                    pass
                else:
                    raise AssertionError(
                        f"Invalid evidence accepted for {tuple(changes)}"
                    )
        transaction.set_rollback(True)


def concurrency_checks():
    route = "audit_events:GET"
    source = uuid4().hex
    first = uuid4()
    second = uuid4()
    policy = load_policy(
        {
            "RESQ_RATE_WINDOW_SECONDS": "3600",
            "RESQ_RATE_BUDGETS": '{"default":{"source":50,"actor":30,"organization":5}}',
        }
    )

    def attempt(args):
        tenant, client_id = args
        try:
            apply_limits(route, source, client_id, tenant)
            return True
        except RateExceeded as error:
            assert 1 <= error.retry_after <= 3600
            return False
        finally:
            connections.close_all()

    with (
        override_settings(REQUEST_PROTECTION=policy),
        ThreadPoolExecutor(max_workers=8) as pool,
    ):
        for tenant in (first, second):
            assert sum(pool.map(attempt, [(tenant, uuid4()) for _ in range(12)])) == 5


if __name__ == "__main__":
    if len(sys.argv) != 2 or sys.argv[1] not in {"clean", "upgrade"}:
        raise SystemExit("Use clean or upgrade with a disposable PostgreSQL database.")
    migrate(sys.argv[1])
    evidence_checks()
    concurrency_checks()
    print(
        f"PASS M02 PostgreSQL {sys.argv[1]}: migration, privileges, invariants and concurrent isolated limits"
    )
