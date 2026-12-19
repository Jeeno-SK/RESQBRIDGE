from django.conf import settings
from django.http import JsonResponse

from apps.identity.services import Rejected
from apps.identity.views import (
    body,
    endpoint,
    expected_version,
    page,
    row_response,
    scope,
    summary,
)
from apps.identity.views import text as topic_text
from apps.witness_reporting.validation import text

from .models import LANGUAGES, TRANSITIONS, GuidanceArticle, GuidanceVersion
from .services import create_article, draft_version, publish_version


def article_result(row):
    return {
        "id": str(row.pk),
        "created_at": row.created_at.isoformat(),
        "topic": row.topic,
        "simulated": True,
    }


def version_result(row):
    return summary(row, "language", "revision", "content", "state") | {
        "article_id": str(row.article_id),
        "topic": row.article.topic,
    }


def admin_result(row):
    return version_result(row) | {
        "simulated": True,
        "cache_allowed": row.cache_allowed,
        "approved_by": str(row.approved_by_id) if row.approved_by_id else None,
        "approved_at": row.approved_at.isoformat() if row.approved_at else None,
    }


@endpoint(("GET",), public=("GET",))
def guidance(request, user):
    language = request.GET.get("language", "en")
    if language not in LANGUAGES:
        raise Rejected(400, "invalid_language")
    publisher = settings.GUIDANCE_PUBLISHER_CODE
    rows = (
        GuidanceVersion.objects.select_related("article").filter(
            article__org__code=publisher,
            article__org__state="active",
            language=language,
            state="published",
        )
        if publisher
        else GuidanceVersion.objects.none()
    )
    return page(
        request, rows, f"guidance-public:{publisher}:{language}", version_result
    )


@endpoint(("GET", "POST"))
def articles(request, user):
    org = scope(request, user)
    if request.method == "GET":
        return page(
            request,
            GuidanceArticle.objects.filter(org_id=org),
            f"guidance-articles:{user.pk}:{org}",
            article_result,
        )
    values = body(request, {"topic": topic_text}, ("topic",))
    row = create_article(user, org, values["topic"].strip(), request.request_id)
    return JsonResponse(article_result(row), status=201)


@endpoint(("GET",))
def versions(request, user):
    org = scope(request, user)
    rows = GuidanceVersion.objects.select_related("article").filter(article__org_id=org)
    return page(
        request,
        rows,
        f"guidance-versions:{user.pk}:{org}",
        admin_result,
        descending=True,
    )


@endpoint(("POST",))
def draft(request, user, identifier):
    org = scope(request, user)
    values = body(
        request,
        {"language": lambda value: value in LANGUAGES, "content": text},
        ("language", "content"),
    )
    row = draft_version(
        user,
        org,
        identifier,
        values["language"],
        values["content"].strip(),
        request.request_id,
    )
    return row_response(row, admin_result(row), 201)


@endpoint(("PATCH",))
def review(request, user, identifier):
    org = scope(request, user)
    version = expected_version(request)
    values = body(
        request,
        {
            "state": lambda value: (
                isinstance(value, str) and value in TRANSITIONS and value != "draft"
            ),
            "cache_allowed": lambda value: value is False,
        },
        ("state",),
    )
    row = publish_version(
        user, org, identifier, version, values["state"], request.request_id
    )
    return row_response(row, admin_result(row))
