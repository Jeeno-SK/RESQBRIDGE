from django.urls import path

from . import views

urlpatterns = [
    path("auth/csrf/", views.csrf),
    path("auth/session/", views.session),
    path("organizations/", views.organizations),
    path("memberships/", views.memberships),
    path("memberships/<uuid:identifier>/", views.membership),
    path("accounts/<uuid:identifier>/", views.account),
]
