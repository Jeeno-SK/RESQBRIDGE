from django.urls import path

from . import views

urlpatterns = [
    path("dispatch/queue/", views.queue, name="dispatch_queue"),
    path(
        "incidents/<uuid:identifier>/timeline/",
        views.timeline,
        name="dispatch_timeline",
    ),
    path(
        "incidents/<uuid:identifier>/provenance/",
        views.provenance,
        name="dispatch_provenance",
    ),
    path(
        "incidents/<uuid:identifier>/decisions/",
        views.decisions,
        name="dispatch_decisions",
    ),
]
