import pytest
from django.test import Client
from django.urls import include, path

from apps.guidance.models import GuidanceVersion
from apps.identity.models import Membership, Organization, User
from apps.security_audit.models import AuditEvent
from common.outbox.models import OutboxEvent
from config.urls import urlpatterns as core_urls

from .test_identity import PASSWORD, login
from .test_incident_reconciliation import write

urlpatterns = [*core_urls, path("api/v1/", include("apps.guidance.urls"))]
pytestmark = pytest.mark.django_db
PUBLIC = "/api/v1/guidance/"
ARTICLES = "/api/v1/guidance-articles/"
VERSIONS = "/api/v1/guidance-versions/"


@pytest.fixture
def users(settings):
    settings.ROOT_URLCONF = __name__
    settings.OUTBOX_RELEASE_PROFILE = "m10"
    settings.GUIDANCE_PUBLISHER_CODE = "synthetic-publisher"
    clients = []
    for code in ("synthetic-publisher", "synthetic-other"):
        org = Organization.objects.create(code=code, display_name=code)
        actor = User.objects.create_user(code, PASSWORD)
        Membership.objects.create(org=org, user=actor, role="admin", state="active")
        client = Client(enforce_csrf_checks=True)
        assert login(client, actor).status_code == 200
        clients.append(client)
    return clients


def draft(client, article, language, content):
    return write(
        client,
        f"{ARTICLES}{article}/versions/",
        {"language": language, "content": content},
    )


def transition(client, row, state, **extra):
    return write(
        client,
        f"{VERSIONS}{row['id']}/",
        {"state": state} | extra,
        method="patch",
        version=row["version"],
    )


def test_publish_replace_and_withdraw(users):
    admin, _ = users
    reader = Client()
    article = write(admin, ARTICLES, {"topic": "Synthetic catalogue example"})
    assert article.status_code == 201
    aid = article.json()["id"]
    assert admin.get(ARTICLES).json()["items"] == [article.json()]
    assert (
        write(admin, ARTICLES, {"topic": "Synthetic catalogue example"}).status_code
        == 409
    )
    old = draft(admin, aid, "en", "Synthetic demonstration entry one").json()
    new = draft(admin, aid, "en", "Synthetic demonstration entry two").json()
    tamil = draft(admin, aid, "ta", "உருவகப் பதிவின் எடுத்துக்காட்டு").json()
    assert reader.get(PUBLIC).json()["items"] == []
    assert transition(admin, old, "published").status_code == 409
    assert transition(admin, old, "approved", cache_allowed=True).status_code == 422
    approved = transition(admin, old, "approved").json()
    assert approved["approved_by"] and approved["approved_at"]
    assert reader.get(PUBLIC).json()["items"] == []
    assert transition(admin, old, "approved").status_code == 412
    published = transition(admin, approved, "published").json()
    result = reader.get(PUBLIC)
    assert result["Cache-Control"] == "no-store"
    assert [row["id"] for row in result.json()["items"]] == [old["id"]]
    assert "approved_by" not in result.json()["items"][0]
    assert reader.get(PUBLIC, {"language": "ta"}).json()["items"] == []
    assert (
        transition(
            admin, transition(admin, tamil, "approved").json(), "published"
        ).status_code
        == 200
    )
    assert [
        row["id"] for row in reader.get(PUBLIC, {"language": "ta"}).json()["items"]
    ] == [tamil["id"]]
    replacement = transition(
        admin, transition(admin, new, "approved").json(), "published"
    ).json()
    history = {row["id"]: row for row in admin.get(VERSIONS).json()["items"]}
    assert history[old["id"]]["state"] == "withdrawn"
    assert history[old["id"]]["approved_at"] == published["approved_at"]
    assert history[new["id"]]["approved_at"] == replacement["approved_at"]
    assert reader.get(PUBLIC).json()["items"][0]["id"] == new["id"]
    assert transition(admin, replacement, "withdrawn").status_code == 200
    assert reader.get(PUBLIC).json()["items"] == []
    assert (
        OutboxEvent.objects.filter(
            event_type="GuidanceVersionApproved", scope_org__isnull=True
        ).count()
        == 3
    )
    assert (
        AuditEvent.objects.filter(
            action="guidance_version_withdrawn", metadata={}
        ).count()
        == 2
    )


def test_tenant_security_and_validation(users, settings):
    admin, outside = users
    empty = Client(enforce_csrf_checks=True)
    aid = write(admin, ARTICLES, {"topic": "Synthetic private draft"}).json()["id"]
    row = draft(admin, aid, "en", "Private synthetic draft").json()
    assert empty.get(ARTICLES).status_code == 401
    assert outside.get(VERSIONS).json()["items"] == []
    assert draft(outside, aid, "en", "Injected outside scope").status_code == 404
    assert transition(outside, row, "approved").status_code == 404
    assert draft(admin, aid, "fr", "Synthetic").status_code == 422
    assert (
        admin.patch(
            f"{VERSIONS}{row['id']}/",
            {"state": "approved"},
            content_type="application/json",
        ).status_code
        == 403
    )
    assert (
        write(
            admin, f"{VERSIONS}{row['id']}/", {"state": "approved"}, method="patch"
        ).status_code
        == 428
    )
    assert empty.get(PUBLIC, {"language": "fr"}).status_code == 400
    own = write(outside, ARTICLES, {"topic": "Synthetic other catalogue"}).json()["id"]
    own = draft(outside, own, "en", "Synthetic other article").json()
    assert (
        transition(
            outside, transition(outside, own, "approved").json(), "published"
        ).status_code
        == 200
    )
    assert empty.get(PUBLIC).json()["items"] == []
    settings.GUIDANCE_PUBLISHER_CODE = ""
    assert empty.get(PUBLIC).json()["items"] == []
    assert GuidanceVersion.objects.get(pk=row["id"]).state == "draft"
