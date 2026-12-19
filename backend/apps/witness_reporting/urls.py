from django.urls import path

from . import views

urlpatterns = [
    path("reports/", views.reports, name="reports"),
    path(
        "reports/<uuid:identifier>/receipt/access/",
        views.receipt_access,
        name="receipt_access",
    ),
    path(
        "reports/<uuid:identifier>/receipt/rotate/",
        views.receipt_rotate,
        name="receipt_rotate",
    ),
    path("reports/<uuid:identifier>/addenda/", views.addenda, name="report_addenda"),
    path(
        "reports/<uuid:identifier>/attachments/",
        views.attachments,
        name="report_attachment",
    ),
]
