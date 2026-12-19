from django.db import transaction
from django.db.models import Max
from django.utils import timezone

from apps.identity.models import Organization
from apps.identity.selectors import check_access
from apps.identity.services import Rejected
from common.audit import record_audit
from common.outbox.services import append_outbox

from .models import TRANSITIONS, GuidanceArticle, GuidanceVersion


def lock_admin(actor, org):
    # Serialize draft and publication changes without granting updates to articles.
    Organization.objects.select_for_update().filter(pk=org, state="active").first()
    if not check_access(actor, org, "admin"):
        raise Rejected(403, "forbidden")


def audit(actor, org, row, action, correlation):
    record_audit(
        action=action,
        target_id=row.pk,
        actor_id=actor.pk,
        org_id=org,
        correlation_id=correlation,
    )


@transaction.atomic
def create_article(actor, org, topic, correlation):
    lock_admin(actor, org)
    row = GuidanceArticle.objects.create(org_id=org, topic=topic)
    audit(actor, org, row, "guidance_article_created", correlation)
    return row


@transaction.atomic
def draft_version(actor, org, identifier, language, content, correlation):
    lock_admin(actor, org)
    article = GuidanceArticle.objects.filter(org_id=org, pk=identifier).first()
    if article is None:
        raise Rejected(404, "not_found")
    latest = (
        GuidanceVersion.objects.filter(article=article, language=language).aggregate(
            Max("revision")
        )["revision__max"]
        or 0
    )
    row = GuidanceVersion.objects.create(
        article=article, language=language, content=content, revision=latest + 1
    )
    audit(actor, org, row, "guidance_version_drafted", correlation)
    return row


@transaction.atomic
def publish_version(actor, org, identifier, version, state, correlation):
    lock_admin(actor, org)
    row = (
        GuidanceVersion.objects.select_related("article")
        .filter(article__org_id=org, pk=identifier)
        .first()
    )
    if row is None:
        raise Rejected(404, "not_found")
    if row.version != version:
        raise Rejected(412, "version_mismatch")
    if state not in TRANSITIONS[row.state]:
        raise Rejected(409, "invalid_guidance_transition")
    if state == "published":
        previous = GuidanceVersion.objects.filter(
            article=row.article, language=row.language, state="published"
        ).first()
        if previous is not None:
            previous.state = "withdrawn"
            previous.version += 1
            previous.save(update_fields=("state", "version"))
            audit(actor, org, previous, "guidance_version_withdrawn", correlation)
    row.state = state
    row.version += 1
    if state == "approved":
        row.approved_by = actor
        row.approved_at = timezone.now()
        append_outbox(
            event_type="GuidanceVersionApproved",
            schema_version=1,
            aggregate_type="guidance_versions",
            aggregate_id=row.pk,
            correlation_id=correlation,
            payload={"guidance_version_id": str(row.pk)},
        )
    row.save(update_fields=("state", "version", "approved_by", "approved_at"))
    audit(actor, org, row, f"guidance_version_{state}", correlation)
    return row
