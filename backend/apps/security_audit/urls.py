from django.urls import path

from . import views

urlpatterns = [
    path("audit-events/", views.audit_events, name="audit_events"),
    path("security-events/", views.security_events, name="security_events"),
]
