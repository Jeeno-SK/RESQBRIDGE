from django.urls import path

from . import views

urlpatterns = [
    path("resources/", views.resources, name="resources"),
    path("resources/<uuid:identifier>/", views.resource, name="resource"),
    path(
        "resources/<uuid:identifier>/history/",
        views.resource_history,
        name="resource_history",
    ),
    path("assignments/", views.assignments, name="assignments"),
    path("assignments/<uuid:identifier>/", views.assignment, name="assignment"),
]
