from uuid import uuid4

from django.conf import settings
from django.db import models
from django.db.models import Q

from apps.security_audit.models import nonblank

LANGUAGES = ("en", "ta")
TRANSITIONS = {
    "draft": ("approved", "rejected"),
    "approved": ("published",),
    "published": ("withdrawn",),
    "rejected": (),
    "withdrawn": (),
}


class GuidanceArticle(models.Model):
    id = models.UUIDField(primary_key=True, default=uuid4, editable=False)
    created_at = models.DateTimeField(auto_now_add=True)
    org = models.ForeignKey("identity.Organization", on_delete=models.PROTECT)
    topic = models.CharField(max_length=120)

    class Meta:
        db_table = "guidance_articles"
        constraints = [
            nonblank("topic", "guidance_topic_nonblank"),
            models.UniqueConstraint(fields=("org", "topic"), name="guidance_org_topic"),
        ]


class GuidanceVersion(models.Model):
    id = models.UUIDField(primary_key=True, default=uuid4, editable=False)
    created_at = models.DateTimeField(auto_now_add=True)
    article = models.ForeignKey(GuidanceArticle, on_delete=models.PROTECT)
    language = models.CharField(max_length=2)
    revision = models.PositiveIntegerField()
    content = models.TextField()
    approved_by = models.ForeignKey(
        settings.AUTH_USER_MODEL, null=True, on_delete=models.PROTECT
    )
    approved_at = models.DateTimeField(null=True)
    cache_allowed = models.BooleanField(default=False)
    state = models.CharField(max_length=120, default="draft")
    version = models.PositiveIntegerField(default=1)

    class Meta:
        db_table = "guidance_versions"
        constraints = [
            nonblank("content", "guidance_content_nonblank"),
            models.CheckConstraint(
                condition=Q(
                    language__in=LANGUAGES,
                    state__in=tuple(TRANSITIONS),
                    revision__gt=0,
                    version__gt=0,
                ),
                name="guidance_version_valid",
            ),
            models.CheckConstraint(
                condition=Q(cache_allowed=False), name="guidance_articles_never_cached"
            ),
            models.CheckConstraint(
                condition=Q(
                    state__in=("draft", "rejected"),
                    approved_at__isnull=True,
                    approved_by__isnull=True,
                )
                | Q(
                    state__in=("approved", "published", "withdrawn"),
                    approved_at__isnull=False,
                    approved_by__isnull=False,
                ),
                name="guidance_approval_provenance",
            ),
            models.UniqueConstraint(
                fields=("article", "language", "revision"),
                name="guidance_unique_revision",
            ),
            models.UniqueConstraint(
                fields=("article", "language"),
                condition=Q(state="published"),
                name="guidance_one_publication",
            ),
        ]
