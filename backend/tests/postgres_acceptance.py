"""Run against the migrated, isolated resq_test database only."""

import os
from uuid import uuid4

import django

os.environ.setdefault("DJANGO_SETTINGS_MODULE", "config.settings")
django.setup()

from django.conf import settings  # noqa: E402
from django.db import IntegrityError, connection, transaction  # noqa: E402

from common.health import read_health  # noqa: E402
from common.outbox.models import ConsumerReceipt, OutboxEvent  # noqa: E402
from common.outbox.services import (  # noqa: E402
    append_outbox,
    apply_consumer,
    claim_next,
    finish,
)


def run():
    if settings.DB_IDENTITY[0] != "resq_test":
        raise RuntimeError("Acceptance requires the isolated test database.")
    assert read_health()
    with connection.cursor() as cursor:
        cursor.execute(
            "SELECT current_setting('server_version_num')::integer, "
            "ST_DWithin(ST_SetSRID(ST_Point(80, 13), 4326)::geography, "
            "ST_SetSRID(ST_Point(80.001, 13), 4326)::geography, 200)"
        )
        server_version, near = cursor.fetchone()
        assert 170000 <= server_version < 180000 and near
    with transaction.atomic(), connection.cursor() as cursor:
        cursor.execute(
            "CREATE TABLE m00_spatial_fixture (longitude numeric CHECK "
            "(longitude BETWEEN -180 AND 180), latitude numeric CHECK "
            "(latitude BETWEEN -90 AND 90))"
        )
        try:
            with transaction.atomic():
                cursor.execute("INSERT INTO m00_spatial_fixture VALUES (181, 13)")
        except IntegrityError:
            pass
        else:
            raise AssertionError(
                "Raw coordinate fixture accepted an out-of-range longitude"
            )
        transaction.set_rollback(True)
    # Roll the complete test back. No synthetic events remain in the test database.
    with transaction.atomic():
        aggregate_id, org_id = uuid4(), uuid4()
        args = dict(
            event_type="MessageDeliveryChanged",
            schema_version=1,
            aggregate_type="messages",
            aggregate_id=aggregate_id,
            scope_org=org_id,
            correlation_id=uuid4(),
            payload={"message_id": str(aggregate_id), "delivery_state": "delivered"},
        )
        assert not OutboxEvent.objects.exists(), "Use an empty isolated test database."
        with transaction.atomic():
            rolled_back = append_outbox(**args)
            transaction.set_rollback(True)
        assert not OutboxEvent.objects.filter(id=rolled_back.id).exists()
        committed = append_outbox(**args)
        leased = claim_next()
        assert leased and leased.id == committed.id
        # Synthetic callback only. No M15 service is implemented or imported.
        effects = []
        assert apply_consumer(
            leased.id, leased.version, "M15", lambda event: effects.append(event.id)
        )
        assert not apply_consumer(
            leased.id, leased.version, "M15", lambda event: effects.append(event.id)
        )
        assert effects == [leased.id]
        assert (
            ConsumerReceipt.objects.filter(event_id=leased.id, consumer="M15").count()
            == 1
        )
        finish(leased.id, leased.version)
        committed.refresh_from_db()
        assert committed.state == "done"
        transaction.set_rollback(True)
    # Exercise a real commit independently of the rollback fixture.
    with transaction.atomic():
        persisted = append_outbox(**args)
    try:
        connection.close()
        with transaction.atomic():
            assert OutboxEvent.objects.filter(id=persisted.id).exists()
            assert not OutboxEvent.objects.filter(id=rolled_back.id).exists()
    finally:
        # The M00-only schema has no tables for later outbox consumers.
        with connection.cursor() as cursor:
            cursor.execute("DELETE FROM outbox_events WHERE id = %s", [persisted.id])
    print(
        "PASS: PostgreSQL 17/PostGIS, spatial fixture, invalid coordinate rejection, commit, rollback and replay"
    )


if __name__ == "__main__":
    run()
