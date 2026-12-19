from django.urls import path

from .views import observations, victim, victims

urlpatterns = [
    path("victims/", victims),
    path("victims/<uuid:identifier>/", victim),
    path("victims/<uuid:identifier>/observations/", observations),
]
