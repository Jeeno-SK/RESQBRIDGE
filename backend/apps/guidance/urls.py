from django.urls import path

from . import views

urlpatterns = [
    path("guidance/", views.guidance),
    path("guidance-articles/", views.articles),
    path("guidance-articles/<uuid:identifier>/versions/", views.draft),
    path("guidance-versions/", views.versions),
    path("guidance-versions/<uuid:identifier>/", views.review),
]
