"""Run M07 migration, proximity and concurrency checks on disposable PostGIS."""

import os
import sys
from concurrent.futures import ThreadPoolExecutor
from datetime import UTC, datetime, timedelta
from uuid import uuid4

import django

os.environ.setdefault("DJANGO_SETTINGS_MODULE", "config.settings")
django.setup()

from django.conf import settings  # noqa: E402
from django.core.management import call_command  # noqa: E402
from django.db import DatabaseError, connection, connections, transaction  # noqa: E402
from django.db.migrations.executor import MigrationExecutor  # noqa: E402

from apps.identity.models import Membership, Organization, User  # noqa: E402
from apps.identity.services import Rejected  # noqa: E402
from apps.incident_reconciliation.models import (  # noqa: E402
    Incident,
    IncidentEvent,
    MatchCandidate,
    ReportLink,
)
from apps.incident_reconciliation.selectors import candidate_result, select_incident  # noqa: E402
from apps.incident_reconciliation.services import (  # noqa: E402
    link_report,
    open_incident,
    transition,
    unlink_report,
)
from apps.location_resolution.services import normalize_observation, resolve_location  # noqa: E402
from apps.witness_reporting.models import Report  # noqa: E402
from apps.witness_reporting.services import submit_report  # noqa: E402

TIME = datetime(2026, 12, 18, tzinfo=UTC)


def seed():
    org = Organization.objects.create(
        code=uuid4().hex, display_name="M07 synthetic", intake=True
    )
    actor = User.objects.create_user("m07-" + uuid4().hex, None)
    Membership.objects.create(org=org, user=actor, role="dispatcher", state="active")

    def report(point, at, accuracy):
        return submit_report(
            org.pk,
            None,
            {
                "client_uuid": uuid4(),
                "description": "Synthetic report",
                "language": "en",
                "point": point,
                "observed_at": at,
                "source": "device",
                "accuracy_m": accuracy,
                "location_note": "Synthetic road",
            },
            uuid4().bytes * 2,
            uuid4(),
        )

    original = report("POINT(0 0)", TIME, 5)
    inside = report("POINT(0.00224 0)", TIME + timedelta(minutes=30), 10)
    outside = report("POINT(0.00226 0)", TIME, 99_999_999)
    observation = normalize_observation(
        actor, org.pk, original.pk, {"source": "report"}, uuid4()
    )
    review = resolve_location(
        actor,
        org.pk,
        observation.pk,
        {
            "point": [0, 0],
            "accuracy_m": 5,
            "rationale": "Synthetic review",
        },
        uuid4(),
    )
    return org, actor, original, inside, outside, review


def rejects(write, sqlstate):
    try:
        with transaction.atomic():
            write()
    except DatabaseError as error:
        assert error.__cause__.sqlstate == sqlstate
    else:
        raise AssertionError(f"Expected database SQLSTATE {sqlstate}")


def verify_constraints(incident, link, candidate):
    history = IncidentEvent.objects.get(incident=incident, sequence=1)
    base = (
        ("created_at", None, "23502"),
        ("org_id", None, "23502"),
        ("org_id", uuid4(), "23503"),
    )
    for row, extras in (
        (
            incident,
            (
                ("opened_by_id", None, "23502"),
                ("opened_by_id", uuid4(), "23503"),
                ("resolution_id", uuid4(), "23503"),
                ("state", None, "23502"),
                ("state", "invalid", "23514"),
                ("version", 0, "23514"),
            ),
        ),
        (
            link,
            (
                ("incident_id", None, "23502"),
                ("incident_id", uuid4(), "23503"),
                ("report_id", None, "23502"),
                ("report_id", uuid4(), "23503"),
                ("linked_by_id", None, "23502"),
                ("linked_by_id", uuid4(), "23503"),
                ("reason", None, "23502"),
                ("reason", " ", "23514"),
                ("version", 0, "23514"),
                ("unlinked_by_id", uuid4(), "23514"),
                ("unlink_reason", " ", "23514"),
            ),
        ),
        (
            candidate,
            (
                ("incident_id", None, "23502"),
                ("incident_id", uuid4(), "23503"),
                ("report_id", None, "23502"),
                ("report_id", uuid4(), "23503"),
                ("state", None, "23502"),
                ("state", "invalid", "23514"),
                ("version", 0, "23514"),
                ("basis", None, "23502"),
                ("basis", " ", "23514"),
                ("method_version", None, "23502"),
                ("method_version", " ", "23514"),
                ("reviewer_id", uuid4(), "23503"),
            ),
        ),
        (
            history,
            (
                ("incident_id", None, "23502"),
                ("incident_id", uuid4(), "23503"),
                ("actor_id", None, "23502"),
                ("actor_id", uuid4(), "23503"),
                ("sequence", None, "23502"),
                ("sequence", 0, "23514"),
                ("event_type", None, "23502"),
                ("event_type", " ", "23514"),
                ("link_id", uuid4(), "23503"),
                ("prior_state", " ", "23514"),
                ("next_state", " ", "23514"),
                ("rationale", None, "23502"),
                ("rationale", " ", "23514"),
            ),
        ),
    ):
        for field, value, code in base + extras:
            rejects(
                lambda: type(row).objects.filter(pk=row.pk).update(**{field: value}),
                code,
            )
        rejects(lambda: row.save(force_insert=True), "23505")
    rejects(
        lambda: IncidentEvent.objects.filter(pk=history.pk).update(sequence=2), "23505"
    )
    rejects(
        lambda: ReportLink.objects.create(
            org_id=link.org_id,
            incident=incident,
            report_id=link.report_id,
            linked_by_id=link.linked_by_id,
            reason="Duplicate",
        ),
        "23505",
    )
    rejects(
        lambda: MatchCandidate.objects.create(
            org_id=candidate.org_id,
            incident=incident,
            report_id=candidate.report_id,
            basis=candidate.basis,
            method_version=candidate.method_version,
        ),
        "23505",
    )


def run(mode):
    assert settings.DB_IDENTITY == ("resq_test", "resq_test_migration")
    assert "incidents" not in connection.introspection.table_names()
    if mode == "upgrade":
        call_command("bootstrap_m04", verbosity=0)
        assert "incidents" not in connection.introspection.table_names()
        fixture = seed()
    call_command("bootstrap_m07", verbosity=0)
    call_command("bootstrap_m07", verbosity=0)
    executor = MigrationExecutor(connection)
    targets = [
        node
        for app in (
            "outbox",
            "identity",
            "security_audit",
            "contenttypes",
            "auth",
            "sessions",
            "witness_reporting",
            "location_resolution",
            "incident_reconciliation",
        )
        for node in executor.loader.graph.leaf_nodes(app)
    ]
    assert not executor.migration_plan(targets)
    org, actor, original, inside, outside, review = (
        fixture if mode == "upgrade" else seed()
    )

    with connection.cursor() as cursor:
        for table, mutable in (
            ("incidents", "state"),
            ("incident_reports", "unlinked_at"),
            ("match_candidates", "state"),
            ("incident_events", None),
        ):
            for privilege, permitted in (
                ("SELECT", True),
                ("INSERT", True),
                ("UPDATE", False),
                ("DELETE", False),
                ("TRUNCATE", False),
            ):
                cursor.execute(
                    "SELECT has_table_privilege(%s,%s,%s)",
                    ["resq_test_runtime", table, privilege],
                )
                assert cursor.fetchone() == (permitted,)
            columns = [("org_id", False)]
            if mutable:
                columns.append((mutable, True))
            for column, permitted in columns:
                cursor.execute(
                    "SELECT has_column_privilege(%s,%s,%s,'UPDATE')",
                    ["resq_test_runtime", table, column],
                )
                assert cursor.fetchone() == (permitted,)

    def create(_):
        try:
            return open_incident(actor, org.pk, review.pk, uuid4()).pk
        finally:
            connections.close_all()

    with ThreadPoolExecutor(max_workers=4) as pool:
        identifiers = set(pool.map(create, range(8)))
    assert len(identifiers) == 1
    incident = Incident.objects.get(pk=identifiers.pop())
    candidate = MatchCandidate.objects.get(incident=incident)
    assert candidate.report_id == inside.pk and candidate.report_id != outside.pk
    assert candidate_result(candidate)["distance_m"] < 250
    assert candidate_result(candidate)["time_difference_s"] == 1800
    assert not ReportLink.objects.exists()
    transition(actor, org.pk, incident.pk, 1, "under_review", None, uuid4())

    def associate(index):
        try:
            return link_report(
                actor, org.pk, incident.pk, inside.pk, f"Reviewed {index}", uuid4()
            ).pk
        except Rejected as error:
            assert error.status == 409
            return None
        finally:
            connections.close_all()

    with ThreadPoolExecutor(max_workers=4) as pool:
        linked = [
            identifier for identifier in pool.map(associate, range(8)) if identifier
        ]
    assert len(linked) == 1
    link = ReportLink.objects.get(pk=linked[0])
    verify_constraints(incident, link, candidate)
    unlink_report(actor, org.pk, link.pk, 1, "Incorrect", uuid4())
    relink = link_report(
        actor, org.pk, incident.pk, inside.pk, "Reviewed again", uuid4()
    )
    assert relink.pk != link.pk
    assert Report.objects.get(pk=original.pk).point == "POINT(0 0)"
    assert Report.objects.get(pk=inside.pk).point == inside.point
    evidence = select_incident(actor, org.pk, incident.pk)
    assert evidence["report_links"][0]["unlinked_at"]
    assert [event["sequence"] for event in evidence["history"]] == list(range(1, 6))
    print(
        f"PASS M07 PostgreSQL {mode}: migrations, constraints, privileges, PostGIS boundaries, concurrency and provenance"
    )


if __name__ == "__main__":
    assert len(sys.argv) == 2 and sys.argv[1] in ("clean", "upgrade")
    run(sys.argv[1])
