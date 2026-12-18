from django.urls import path

from . import views

urlpatterns = [
    path("incidents/", views.incidents, name="incidents"),
    path("incidents/<uuid:identifier>/", views.incident, name="incident"),
    path(
        "incidents/<uuid:identifier>/match-candidates/",
        views.candidates,
        name="incident_candidates",
    ),
    path(
        "match-candidates/<uuid:identifier>/", views.candidate, name="match_candidate"
    ),
    path(
        "incidents/<uuid:identifier>/report-links/", views.links, name="incident_links"
    ),
    path(
        "incident-reports/<uuid:identifier>/unlink/",
        views.unlink,
        name="incident_unlink",
    ),
]
