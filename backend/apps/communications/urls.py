from django.urls import path

from . import views

urlpatterns = [
    path("messages/", views.messages, name="messages"),
    path(
        "messages/<uuid:identifier>/attempts/",
        views.message_attempts,
        name="message_attempts",
    ),
    path(
        "messages/<uuid:identifier>/retry/", views.message_retry, name="message_retry"
    ),
    path(
        "messages/<uuid:identifier>/acknowledge/",
        views.message_acknowledge,
        name="message_acknowledge",
    ),
]
