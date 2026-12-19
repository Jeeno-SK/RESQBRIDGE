"""Verify the M10 constraints on an isolated PostGIS runtime connection."""

import os
from concurrent.futures import ThreadPoolExecutor
from threading import Barrier
from uuid import uuid4

import django

os.environ.setdefault("DJANGO_SETTINGS_MODULE", "config.settings")
django.setup()

from django.conf import settings  # noqa: E402
from django.db import DatabaseError, connection, connections, transaction  # noqa: E402

from apps.guidance.models import GuidanceVersion  # noqa: E402
from apps.guidance.services import create_article, draft_version, publish_version  # noqa: E402
from apps.identity.models import Membership  # noqa: E402
from common.outbox.models import OutboxEvent  # noqa: E402


def main():
    assert settings.DB_IDENTITY[0] == "resq_test"
    assert (
        settings.OUTBOX_RELEASE_PROFILE in {"m10", "stage3"}
        and os.environ["RESQ_DB_PURPOSE"] == "runtime"
    )
    member = Membership.objects.select_related("user").get(
        user__login="m10-admin", role="admin", state="active"
    )
    actor, org = member.user, member.org_id
    article = create_article(actor, org, f"Synthetic DB fixture {uuid4()}", uuid4())
    barrier = Barrier(2)

    def create(index):
        try:
            barrier.wait(timeout=10)
            return draft_version(
                actor, org, article.pk, "en", f"Synthetic test entry {index}", uuid4()
            )
        finally:
            connections.close_all()

    with ThreadPoolExecutor(max_workers=2) as pool:
        rows = sorted(pool.map(create, range(2)), key=lambda row: row.revision)
    assert [row.revision for row in rows] == [1, 2]
    for row in rows:
        reviewed = publish_version(actor, org, row.pk, 1, "approved", uuid4())
        assert (
            OutboxEvent.objects.filter(
                aggregate_id=row.pk,
                event_type="GuidanceVersionApproved",
                scope_org__isnull=True,
            ).count()
            == 1
        )
        publish_version(actor, org, row.pk, reviewed.version, "published", uuid4())
    assert list(
        GuidanceVersion.objects.filter(article=article)
        .order_by("revision")
        .values_list("state", flat=True)
    ) == ["withdrawn", "published"]
    for invalid in (
        lambda: GuidanceVersion.objects.filter(pk=rows[0].pk).update(
            content="Overwritten"
        ),
        lambda: GuidanceVersion.objects.filter(pk=rows[1].pk).update(
            state="draft", version=4
        ),
        lambda: GuidanceVersion.objects.filter(pk=rows[1].pk).update(
            approved_by_id=None
        ),
    ):
        try:
            with transaction.atomic():
                invalid()
        except DatabaseError:
            pass
        else:
            raise AssertionError("PostgreSQL accepted an invalid guidance edit")
    with connection.cursor() as cursor:
        cursor.execute(
            "SELECT has_table_privilege('guidance_articles', 'UPDATE'), has_table_privilege('guidance_versions', 'DELETE')"
        )
        assert cursor.fetchone() == (False, False)
    print(
        "PASS M10 PostgreSQL concurrent revisions, single publication, immutable approval and runtime privileges"
    )


if __name__ == "__main__":
    main()
