from django.urls import path

from . import views

urlpatterns = [
    path("location-observations/", views.observations, name="location_observations"),
    path(
        "location-observations/<uuid:identifier>/",
        views.observation,
        name="location_observation",
    ),
    path(
        "location-observations/<uuid:identifier>/resolutions/",
        views.resolutions,
        name="location_resolutions",
    ),
]
