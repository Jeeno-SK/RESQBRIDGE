"""Exercise M12 on a disposable PostGIS database."""

import os
import sys
from concurrent.futures import ThreadPoolExecutor
from uuid import uuid4

import django

os.environ.setdefault("DJANGO_SETTINGS_MODULE", "config.settings")
django.setup()

from django.core.management import call_command  # noqa: E402

from apps.dispatch_center.models import DispatchDecision  # noqa: E402
from apps.dispatch_center.services import record_decision  # noqa: E402
from apps.identity.services import Rejected  # noqa: E402
from apps.incident_reconciliation.services import open_incident  # noqa: E402
from apps.security_audit.models import AuditEvent  # noqa: E402
from common.outbox.models import OutboxEvent  # noqa: E402

from .postgres_incident_acceptance import (  # noqa: E402
    connection,
    connections,
    rejects,
    seed,
)


def run(mode):
    assert connection.settings_dict["NAME"] == "resq_test"
    assert "dispatch_decisions" not in connection.introspection.table_names()
    if mode == "upgrade":
        call_command("bootstrap_m07", verbosity=0)
        org, actor, *_ = seed()
        incident = open_incident(actor, org.pk, None, uuid4())
    call_command("bootstrap_m12", verbosity=0)
    call_command("bootstrap_m12", verbosity=0)
    if mode == "clean":
        org, actor, *_ = seed()
        incident = open_incident(actor, org.pk, None, uuid4())
    from django.db.migrations.executor import MigrationExecutor

    executor = MigrationExecutor(connection)
    targets = [
        node
        for node in executor.loader.graph.leaf_nodes()
        if node[0] not in {"communications", "resource_coordination"}
    ]
    assert not executor.migration_plan(targets)
    operation = uuid4()

    def record(index):
        try:
            result = record_decision(
                actor,
                org.pk,
                incident.pk,
                incident.version,
                operation,
                "Review synthetic incident",
                f"Rationale {index % 2}",
                uuid4(),
            )
            return result.pk
        except Rejected as error:
            assert error.status == 409
            return None
        finally:
            connections.close_all()

    with ThreadPoolExecutor(max_workers=4) as pool:
        outcomes = list(pool.map(record, range(8)))
    assert outcomes.count(None) == 4
    ids = {identifier for identifier in outcomes if identifier}
    assert len(ids) == 1
    row = DispatchDecision.objects.get(pk=ids.pop())
    assert DispatchDecision.objects.count() == 1
    assert (
        AuditEvent.objects.filter(
            action="dispatch_decision_recorded", target_id=row.pk
        ).count()
        == 1
    )
    assert (
        OutboxEvent.objects.filter(
            event_type="DispatchDecisionRecorded", aggregate_id=row.pk
        ).count()
        == 1
    )

    values = {
        "org": org,
        "actor": actor,
        "incident": incident,
        "decision": "Synthetic",
        "rationale": "Synthetic",
        "operation_id": uuid4(),
    }
    for field in ("org", "actor", "incident", "operation_id", "decision", "rationale"):
        rejects(
            lambda: DispatchDecision.objects.create(**(values | {field: None})), "23502"
        )
    for field in ("org_id", "actor_id", "incident_id"):
        parameters = values.copy()
        del parameters[field.removesuffix("_id")]
        rejects(
            lambda: DispatchDecision.objects.create(**(parameters | {field: uuid4()})),
            "23503",
        )
    for field in ("decision", "rationale"):
        rejects(
            lambda: DispatchDecision.objects.create(**(values | {field: " "})), "23514"
        )
    rejects(
        lambda: DispatchDecision.objects.create(
            **(values | {"operation_id": operation})
        ),
        "23505",
    )
    with connection.cursor() as cursor:
        for privilege, permitted in (
            ("SELECT", True),
            ("INSERT", True),
            ("UPDATE", False),
            ("DELETE", False),
            ("TRUNCATE", False),
        ):
            cursor.execute(
                "SELECT has_table_privilege(%s,%s,%s)",
                ["resq_test_runtime", "dispatch_decisions", privilege],
            )
            assert cursor.fetchone() == (permitted,)
    print(
        f"PASS M12 PostgreSQL {mode}: migrations, constraints, privileges, concurrent replay, audit and outbox"
    )


if __name__ == "__main__":
    assert len(sys.argv) == 2 and sys.argv[1] in ("clean", "upgrade")
    run(sys.argv[1])
