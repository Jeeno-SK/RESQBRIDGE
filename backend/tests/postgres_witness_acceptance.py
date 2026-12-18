"""Run M03 schema and concurrency checks in a disposable PostgreSQL test project."""

import os
import sys
from concurrent.futures import ThreadPoolExecutor
from uuid import uuid4

import django

os.environ.setdefault("DJANGO_SETTINGS_MODULE", "config.settings")
django.setup()

from django.conf import settings  # noqa: E402
from django.core.management import call_command  # noqa: E402
from django.db import connection, connections, transaction  # noqa: E402
from django.db.migrations.executor import MigrationExecutor  # noqa: E402

from apps.identity.models import Membership, Organization, User  # noqa: E402
from apps.witness_reporting.models import Receipt, Report  # noqa: E402
from apps.witness_reporting.services import submit_report  # noqa: E402
from common.audit import record_audit  # noqa: E402
from common.outbox.models import OutboxEvent  # noqa: E402


def migrations(mode):
    assert settings.DB_IDENTITY == ("resq_test", "resq_test_migration")
    assert "reports" not in connection.introspection.table_names()
    event = None
    if mode == "upgrade":
        call_command("bootstrap_m02")
        assert "reports" not in connection.introspection.table_names()
        org = Organization.objects.create(
            code=uuid4().hex, display_name="M02 evidence fixture"
        )
        with transaction.atomic():
            event = record_audit(
                action="organization_created",
                target_id=org.pk,
                org_id=org.pk,
                actor_id=None,
                correlation_id=uuid4(),
            )
    call_command("bootstrap_m03")
    call_command("bootstrap_m03")
    executor = MigrationExecutor(connection)
    targets = [
        node
        for app in sorted(executor.loader.migrated_apps)
        if app
        not in {
            "location_resolution",
            "incident_reconciliation",
            "dispatch_center",
            "communications",
            "resource_coordination",
        }
        for node in executor.loader.graph.leaf_nodes(app)
    ]
    assert not executor.migration_plan(targets)
    if event:
        event.refresh_from_db()
        assert event.target_id == org.pk and event.org_id == org.pk
    with connection.cursor() as cursor:
        cursor.execute(
            "SELECT type FROM geography_columns WHERE f_table_name = 'reports' AND f_geography_column = 'point'"
        )
        assert cursor.fetchone() == ("Point",)
        for table in ("reports", "report_addenda", "attachments"):
            for privilege, expected in (
                ("INSERT", True),
                ("SELECT", True),
                ("UPDATE", False),
                ("DELETE", False),
            ):
                cursor.execute(
                    "SELECT has_table_privilege(%s,%s,%s)",
                    ["resq_test_runtime", table, privilege],
                )
                assert cursor.fetchone() == (expected,)


def concurrency():
    org = Organization.objects.create(
        code=uuid4().hex, display_name="Concurrency fixture", intake=True
    )
    values = {
        "client_uuid": uuid4(),
        "language": "en",
        "source": "manual",
        "description": "Synthetic only",
        "point": "POINT(80 13)",
    }
    actor = User.objects.create_user("pg-fixture-" + uuid4().hex, None)
    Membership.objects.create(org=org, user=actor, role="reporter", state="active")
    retry_values = values | {"client_uuid": uuid4()}

    def submit(_):
        try:
            return submit_report(org.pk, None, values, b"A" * 32, uuid4()).pk
        finally:
            connections.close_all()

    with ThreadPoolExecutor(max_workers=4) as workers:
        identifiers = set(workers.map(submit, range(8)))
    assert len(identifiers) == 1
    report_id = identifiers.pop()
    assert Report.objects.get(pk=report_id).point == "POINT(80 13)"
    assert Receipt.objects.filter(report_id=report_id).count() == 1
    assert (
        OutboxEvent.objects.filter(
            aggregate_id=report_id, event_type="ReportReceived"
        ).count()
        == 1
    )

    owned = submit_report(org.pk, actor, retry_values, None, uuid4())
    assert not Receipt.objects.filter(report=owned).exists()


if __name__ == "__main__":
    assert len(sys.argv) == 2 and sys.argv[1] in ("clean", "upgrade")
    migrations(sys.argv[1])
    concurrency()
    print(
        f"PASS M03 PostgreSQL {sys.argv[1]}: geography, privileges, migration and concurrent replay"
    )
