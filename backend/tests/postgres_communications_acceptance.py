"""Disposable PostgreSQL verification for M16 and outbox profile migration."""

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
from django.test.utils import override_settings  # noqa: E402

from apps.communications.models import DeliveryAttempt, Message, MessageAcknowledgement  # noqa: E402
from apps.communications.services import (  # noqa: E402
    acknowledge_message,
    process_attempt,
    queue_message,
)
from apps.dispatch_center.services import record_decision  # noqa: E402
from apps.identity.models import Membership  # noqa: E402
from apps.incident_reconciliation.services import open_incident, transition  # noqa: E402
from apps.security_audit.models import AuditEvent  # noqa: E402
from common.audit import record_audit  # noqa: E402
from common.outbox.dispatcher import dispatch_one  # noqa: E402
from common.outbox.models import ConsumerReceipt, OutboxEvent  # noqa: E402
from common.outbox.services import append_outbox  # noqa: E402

from .postgres_incident_acceptance import rejects, seed  # noqa: E402


def verify_history():
    call_command("bootstrap_m12", verbosity=0)
    executor = MigrationExecutor(connection)
    target = [("outbox", "0002_payload_object")]
    executor.migrate(target)
    historical = executor.loader.project_state(target).apps
    Event = historical.get_model("outbox", "OutboxEvent")
    Receipt = historical.get_model("outbox", "ConsumerReceipt")
    aggregate = uuid4()
    legacy = Event.objects.create(
        event_type="MessageDeliveryChanged",
        schema_version=1,
        aggregate_type="messages",
        aggregate_id=aggregate,
        scope_org=uuid4(),
        correlation_id=uuid4(),
        payload={"message_id": str(aggregate), "delivery_state": "delivered"},
    )
    Receipt.objects.create(event_id=legacy.pk, consumer="M15")
    return legacy.pk


def verify_constraints(message):
    attempt = message.deliveryattempt_set.get()
    acknowledgement = MessageAcknowledgement.objects.get(message=message)
    for row, required, references, invalid in (
        (
            message,
            (
                "created_at",
                "org_id",
                "incident_id",
                "recipient_id",
                "source_event_id",
                "template",
                "state",
                "version",
            ),
            ("org_id", "incident_id", "recipient_id", "source_event_id"),
            {"template": " "},
        ),
        (
            attempt,
            ("created_at", "org_id", "message_id", "attempt", "outcome"),
            ("org_id", "message_id"),
            {"attempt": 0, "outcome": " ", "error_code": " "},
        ),
        (
            acknowledgement,
            ("created_at", "org_id", "message_id", "actor_id"),
            ("org_id", "message_id", "actor_id"),
            {},
        ),
    ):
        rows = type(row).objects.filter(pk=row.pk)
        for field in required:
            rejects(lambda: rows.update(**{field: None}), "23502")
        for field in references:
            rejects(lambda: rows.update(**{field: uuid4()}), "23503")
        for field, value in invalid.items():
            rejects(lambda: rows.update(**{field: value}), "23514")
    rejects(
        lambda: Message.objects.create(
            org_id=message.org_id,
            incident_id=message.incident_id,
            recipient_id=message.recipient_id,
            source_event_id=message.source_event_id,
            template=message.template,
        ),
        "23505",
    )


def verify_full_profile(message):
    with override_settings(OUTBOX_RELEASE_PROFILE="full"), transaction.atomic():
        event = append_outbox(
            event_type="MessageDeliveryChanged",
            schema_version=1,
            aggregate_type="messages",
            aggregate_id=message.pk,
            scope_org=message.org_id,
            correlation_id=uuid4(),
            payload={"message_id": str(message.pk), "delivery_state": "delivered"},
        )
    assert event.required_consumers == ["M15"]

    def fixture_effect(row):
        record_audit(
            action="message_attempt_recorded",
            target_id=row.aggregate_id,
            actor_id=None,
            org_id=row.scope_org,
            correlation_id=row.correlation_id,
        )

    with override_settings(OUTBOX_RELEASE_PROFILE="full"):
        assert dispatch_one({"M15": fixture_effect})
    event.refresh_from_db()
    assert event.state == "done"
    assert ConsumerReceipt.objects.filter(event=event, consumer="M15").count() == 1
    assert AuditEvent.objects.filter(correlation_id=event.correlation_id).count() == 1


def run(mode):
    assert settings.DB_IDENTITY == ("resq_test", "resq_test_migration")
    assert "messages" not in connection.introspection.table_names()
    legacy = verify_history() if mode == "upgrade" else None
    call_command("bootstrap_m16", verbosity=0)
    call_command("bootstrap_m16", verbosity=0)
    executor = MigrationExecutor(connection)
    targets = [
        node
        for node in executor.loader.graph.leaf_nodes()
        if node[0] != "resource_coordination"
    ]
    assert not executor.migration_plan(targets)
    if legacy:
        assert OutboxEvent.objects.get(pk=legacy).required_consumers == ["M15"]
        rejects(
            lambda: OutboxEvent.objects.filter(pk=legacy).update(required_consumers=[]),
            "P0001",
        )
        assert ConsumerReceipt.objects.filter(event_id=legacy, consumer="M15").exists()

    org, actor, *_ = seed()
    incident = open_incident(actor, org.pk, None, uuid4())
    incident = transition(actor, org.pk, incident.pk, 1, "under_review", None, uuid4())
    decision = record_decision(
        actor,
        org.pk,
        incident.pk,
        incident.version,
        uuid4(),
        "Synthetic",
        "Review",
        uuid4(),
    )
    member = Membership.objects.get(org=org, user=actor, role="dispatcher")

    def concurrent(task):
        def invoke(_):
            try:
                return task()
            finally:
                connections.close_all()

        with ThreadPoolExecutor(max_workers=4) as pool:
            return list(pool.map(invoke, range(8)))

    with override_settings(OUTBOX_RELEASE_PROFILE="mvp"):
        messages = concurrent(
            lambda: (
                queue_message(
                    actor,
                    org.pk,
                    incident.pk,
                    decision.pk,
                    member.pk,
                    "incident_review",
                    uuid4(),
                ).pk
            )
        )
        assert len(set(messages)) == 1
        assert Message.objects.count() == 1
        assert sum(concurrent(process_attempt)) == 2
        assert DeliveryAttempt.objects.count() == 1
        row = Message.objects.get()
        assert row.state == "delivered"
        results = concurrent(
            lambda: acknowledge_message(actor, row.pk, row.version, uuid4()).pk
        )
        assert set(results) == {row.pk}
        assert MessageAcknowledgement.objects.count() == 1
        rejects(
            lambda: Message.objects.filter(pk=row.pk).update(state="unknown"), "23514"
        )
        rejects(lambda: Message.objects.filter(pk=row.pk).update(version=0), "23514")
        rejects(
            lambda: DeliveryAttempt.objects.create(
                org=org,
                message=row,
                attempt=1,
                outcome="delivered",
            ),
            "23505",
        )
        rejects(
            lambda: MessageAcknowledgement.objects.create(
                org=org,
                message=row,
                actor=actor,
            ),
            "23505",
        )
        assert OutboxEvent.objects.filter(event_type="MessageAcknowledged").count() == 1
        while dispatch_one({}):
            pass
        assert not OutboxEvent.objects.exclude(state="done").exists()
        assert ConsumerReceipt.objects.count() == int(legacy is not None)
    verify_constraints(row)
    verify_full_profile(row)
    with connection.cursor() as cursor:
        for table in ("messages", "delivery_attempts", "message_acknowledgements"):
            for privilege, allowed in (
                ("SELECT", True),
                ("INSERT", True),
                ("UPDATE", False),
                ("DELETE", False),
                ("TRUNCATE", False),
            ):
                cursor.execute(
                    "SELECT has_table_privilege(%s, %s, %s)",
                    ["resq_test_runtime", table, privilege],
                )
                assert cursor.fetchone() == (allowed,)
    print(
        f"PASS M16 PostgreSQL {mode}: migration, privileges, concurrent delivery, replay, acknowledgement and obligations"
    )


if __name__ == "__main__":
    assert len(sys.argv) == 2 and sys.argv[1] in {"clean", "upgrade"}
    run(sys.argv[1])
