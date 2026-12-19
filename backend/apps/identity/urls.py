from django.urls import path

from . import views

urlpatterns = [
    path("auth/csrf/", views.csrf, name="csrf"),
    path("auth/session/", views.session, name="session"),
    path("organizations/", views.organizations, name="organizations"),
    path("memberships/", views.memberships, name="memberships"),
    path("memberships/<uuid:identifier>/", views.membership, name="membership"),
    path("accounts/<uuid:identifier>/", views.account, name="account"),
]
