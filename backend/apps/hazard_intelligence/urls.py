from django.urls import path

from .views import observations, review

urlpatterns = [
    path("hazard-observations/", observations),
    path("hazard-observations/<uuid:identifier>/", review),
]
