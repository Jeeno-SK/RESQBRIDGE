"""Check the identity migration graph and upgrade fixture in an isolated database."""

import os
import sys
from uuid import uuid4

import django

os.environ.setdefault(
    "DJANGO_SETTINGS_MODULE",
    "config.settings" if "RESQ_DB_PURPOSE" in os.environ else "config.test_settings",
)
django.setup()

from django.conf import settings  # noqa: E402
from django.core.management import call_command  # noqa: E402
from django.db import connection  # noqa: E402
from django.db.migrations.executor import MigrationExecutor  # noqa: E402

from apps.identity.models import User  # noqa: E402
from common.outbox.models import OutboxEvent  # noqa: E402


def run(mode):
    if connection.vendor == "postgresql":
        assert settings.DB_IDENTITY == ("resq_test", "resq_test_migration")
    else:
        assert connection.settings_dict["NAME"] == ":memory:"
    assert "users" not in connection.introspection.table_names()
    row = None
    if mode == "upgrade":
        if connection.vendor == "postgresql":
            call_command("bootstrap_m00", verbosity=0)
        else:
            call_command("migrate", "outbox", verbosity=0)
        assert "users" not in connection.introspection.table_names()
        row = OutboxEvent.objects.create(
            event_type="MembershipChanged",
            schema_version=1,
            aggregate_type="memberships",
            aggregate_id=uuid4(),
            correlation_id=uuid4(),
            scope_org=uuid4(),
            payload={},
        )
    try:
        if connection.vendor == "postgresql":
            call_command("bootstrap_m01", verbosity=0)
            call_command("bootstrap_m01", verbosity=0)
        else:
            call_command("migrate", verbosity=0)
            call_command("migrate", verbosity=0)
        executor = MigrationExecutor(connection)
        targets = [
            node
            for app in sorted(executor.loader.migrated_apps)
            if app
            not in {
                "security_audit",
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
        applied = executor.recorder.applied_migrations()
        initial = applied["identity", "0001_initial"].applied
        assert initial <= applied["sessions", "0001_initial"].applied
        assert initial <= applied["auth", "0001_initial"].applied
        tables = set(connection.introspection.table_names())
        assert "auth_user" not in tables
        assert {
            "users",
            "organizations",
            "memberships",
            "django_session",
            "identity_enrollments",
            "identity_platform_grants",
        } <= tables
        user = User.objects.create_user(
            "migration-" + str(uuid4()), "synthetic-migration-fixture"
        )
        assert user.check_password("synthetic-migration-fixture")
        historical = executor.loader.project_state(targets).apps
        historical.get_model("identity", "User").objects.filter(pk=user.pk).delete()
        if row:
            assert OutboxEvent.objects.filter(
                pk=row.pk, correlation_id=row.correlation_id
            ).exists()
    finally:
        if row:
            cleanup = MigrationExecutor(connection)
            outbox_targets = cleanup.loader.graph.leaf_nodes("outbox")
            outbox_apps = cleanup.loader.project_state(outbox_targets).apps
            outbox_apps.get_model("outbox", "OutboxEvent").objects.filter(
                pk=row.pk
            ).delete()
    print(f"PASS: {connection.vendor} {mode}, repeat migration and schema checks")


if __name__ == "__main__":
    if len(sys.argv) != 2 or sys.argv[1] not in {"clean", "upgrade"}:
        raise SystemExit("Specify clean or upgrade in a disposable test database.")
    run(sys.argv[1])
