from django.conf import settings
from django.urls import include, path

from common import health

urlpatterns = [
    path("api/v1/", include("apps.identity.urls")),
    path("api/v1/", include("apps.security_audit.urls")),
    path("api/v1/", include("apps.witness_reporting.urls")),
    path("api/v1/", include("apps.location_resolution.urls")),
    path("api/v1/", include("apps.incident_reconciliation.urls")),
    path("api/v1/", include("apps.dispatch_center.urls")),
    path("api/v1/", include("apps.communications.urls")),
    path("api/v1/", include("apps.resource_coordination.urls")),
    path("api/v1/health/live/", health.live),
    path("api/v1/health/ready/", health.ready),
]
if settings.OUTBOX_RELEASE_PROFILE in {"m08", "stage3"}:
    urlpatterns.append(path("api/v1/", include("apps.hazard_intelligence.urls")))
if settings.OUTBOX_RELEASE_PROFILE in {"m09", "stage3"}:
    urlpatterns.append(path("api/v1/", include("apps.victim_management.urls")))
if settings.OUTBOX_RELEASE_PROFILE in {"m10", "stage3"}:
    urlpatterns.append(path("api/v1/", include("apps.guidance.urls")))

handler400 = "common.errors.bad_request"
handler403 = "common.errors.forbidden"
handler404 = "common.errors.not_found"
handler500 = "common.errors.server_error"
