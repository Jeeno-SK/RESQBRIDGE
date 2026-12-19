"""Run M13 concurrency and migration checks on disposable PostGIS."""

import os
import sys
from concurrent.futures import ThreadPoolExecutor
from threading import Barrier
from uuid import uuid4

import django

os.environ.setdefault("DJANGO_SETTINGS_MODULE", "config.settings")
django.setup()

from django.conf import settings  # noqa: E402
from django.core.management import call_command  # noqa: E402
from django.db import connection, connections  # noqa: E402
from django.db.migrations.executor import MigrationExecutor  # noqa: E402

from apps.dispatch_center.services import record_decision  # noqa: E402
from apps.identity.models import Membership, User  # noqa: E402
from apps.identity.services import Rejected  # noqa: E402
from apps.incident_reconciliation.services import open_incident, transition  # noqa: E402
from apps.resource_coordination.models import ACTIVE, Assignment, ResourceStatusEvent  # noqa: E402
from apps.resource_coordination.services import (  # noqa: E402
    create_resource,
    propose_assignment,
    transition_assignment,
)
from apps.security_audit.models import AuditEvent  # noqa: E402
from common.outbox.models import OutboxEvent  # noqa: E402

from .postgres_incident_acceptance import rejects, seed  # noqa: E402


def fixture():
    org, actor, *_ = seed()
    incident = open_incident(actor, org.pk, None, uuid4())
    incident = transition(actor, org.pk, incident.pk, 1, "under_review", None, uuid4())
    decisions = [
        record_decision(
            actor,
            org.pk,
            incident.pk,
            incident.version,
            uuid4(),
            f"Synthetic {index}",
            "Human review",
            uuid4(),
        )
        for index in range(2)
    ]
    responder = User.objects.create_user("responder-" + uuid4().hex, None)
    member = Membership.objects.create(
        org=org, user=responder, role="responder", state="active"
    )
    return org, actor, responder, member, decisions


def verify_constraints(resource, assignment):
    event = ResourceStatusEvent.objects.filter(assignment=assignment).latest("sequence")
    for row, required, references, invalid, distinct in (
        (
            resource,
            ("created_at", "org_id", "code", "category", "state", "version"),
            ("org_id",),
            {"code": " ", "category": " ", "state": "reserved", "version": 0},
            {"code": "SIM-DISTINCT"},
        ),
        (
            event,
            (
                "created_at",
                "org_id",
                "resource_id",
                "actor_id",
                "sequence",
                "next_state",
                "reason",
            ),
            ("org_id", "resource_id", "assignment_id", "actor_id"),
            {"sequence": 0, "prior_state": " ", "next_state": " ", "reason": " "},
            {"sequence": event.sequence + 100},
        ),
        (
            assignment,
            (
                "created_at",
                "org_id",
                "resource_id",
                "decision_id",
                "responder_id",
                "assigned_by_id",
                "state",
                "version",
            ),
            (
                "org_id",
                "resource_id",
                "decision_id",
                "responder_id",
                "assigned_by_id",
                "accepted_by_id",
            ),
            {"state": "offline", "version": 0},
            {"state": "proposed"},
        ),
    ):
        model = type(row)
        values = {
            field.attname: getattr(row, field.attname) for field in row._meta.fields
        }
        rejects(lambda: model.objects.create(**(values | distinct)), "23505")
        rows = model.objects.filter(pk=row.pk)
        for field in required:
            rejects(lambda: rows.update(**{field: None}), "23502")
        for field in references:
            rejects(lambda: rows.update(**{field: uuid4()}), "23503")
        for field, value in invalid.items():
            rejects(lambda: rows.update(**{field: value}), "23514")
    rejects(
        lambda: type(resource).objects.create(
            org_id=resource.org_id,
            code=resource.code,
            category=resource.category,
        ),
        "23505",
    )
    rows = Assignment.objects.filter(pk=assignment.pk)
    rejects(lambda: rows.update(accepted_by_id=None), "23514")
    rejects(lambda: rows.update(accepted_at=None), "23514")


def run(mode):
    assert settings.DB_IDENTITY == ("resq_test", "resq_test_migration")
    assert "assignments" not in connection.introspection.table_names()
    if mode == "upgrade":
        call_command("bootstrap_m16", verbosity=0)
        prior = fixture()
        assert "assignments" not in connection.introspection.table_names()
    call_command("bootstrap_m13", verbosity=0)
    call_command("bootstrap_m13", verbosity=0)
    executor = MigrationExecutor(connection)
    assert not executor.migration_plan(executor.loader.graph.leaf_nodes())
    org, actor, responder, member, decisions = prior if mode == "upgrade" else fixture()
    resource = create_resource(actor, org.pk, "SIM-TEST", "ambulance", uuid4())
    proposals = [
        propose_assignment(actor, org.pk, resource.pk, decision.pk, member.pk, uuid4())
        for decision in decisions
    ]
    barrier = Barrier(2)

    def reserve(proposal):
        barrier.wait(timeout=15)
        try:
            return transition_assignment(
                actor, proposal.pk, org.pk, 1, "reserved", uuid4()
            ).pk
        except Rejected as error:
            assert error.status == 409 and error.code == "resource_unavailable"
            return None
        finally:
            connections.close_all()

    with ThreadPoolExecutor(max_workers=2) as pool:
        results = list(pool.map(reserve, proposals))
    assert results.count(None) == 1
    assert Assignment.objects.filter(resource=resource, state__in=ACTIVE).count() == 1
    winner = Assignment.objects.get(
        pk=next(identifier for identifier in results if identifier)
    )
    loser = Assignment.objects.exclude(pk=winner.pk).get()
    rejects(
        lambda: Assignment.objects.filter(pk=loser.pk).update(state="reserved"), "23505"
    )
    rejects(
        lambda: Assignment.objects.filter(pk=loser.pk).update(state="accepted"), "23514"
    )
    rejects(
        lambda: ResourceStatusEvent.objects.filter(
            resource=resource, sequence=1
        ).update(sequence=2),
        "23505",
    )
    first = transition_assignment(responder, winner.pk, org.pk, 2, "accepted", uuid4())
    assert first.accepted_by_id == responder.pk
    transition_assignment(responder, winner.pk, org.pk, 3, "active", uuid4())
    transition_assignment(responder, winner.pk, org.pk, 4, "completed", uuid4())
    assert (
        transition_assignment(actor, loser.pk, org.pk, 1, "reserved", uuid4()).state
        == "reserved"
    )
    assert (
        OutboxEvent.objects.filter(
            scope_org=org.pk, event_type="ResourceReserved"
        ).count()
        == 2
    )
    assert AuditEvent.objects.filter(org=org, action="assignment_changed").count() == 7
    history = list(
        ResourceStatusEvent.objects.filter(resource=resource).order_by("sequence")
    )
    assert [row.sequence for row in history] == list(range(1, 9))
    assert [row.actor_id for row in history[-4:-1]] == [responder.pk] * 3
    winner.refresh_from_db()
    verify_constraints(resource, winner)
    with connection.cursor() as cursor:
        for table in ("resources", "assignments", "resource_status_events"):
            for privilege, expected in (
                ("INSERT", True),
                ("SELECT", True),
                ("DELETE", False),
                ("TRUNCATE", False),
                ("UPDATE", False),
            ):
                cursor.execute(
                    "SELECT has_table_privilege(%s, %s, %s)",
                    ["resq_test_runtime", table, privilege],
                )
                assert cursor.fetchone() == (expected,)
    print(
        f"PASS M13 PostgreSQL {mode}: one winning reservation, constraints, audit, history and release"
    )


if __name__ == "__main__":
    assert len(sys.argv) == 2 and sys.argv[1] in {"clean", "upgrade"}
    run(sys.argv[1])
