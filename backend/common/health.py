from django.conf import settings
from django.db import DatabaseError, connection
from django.http import JsonResponse

from .errors import api_error
from .simulation import UnsafeEnvironment, verify_database_identity


def read_health():
    try:
        with connection.cursor() as cursor:
            verify_database_identity(cursor, settings.DB_IDENTITY)
            cursor.execute(
                "SELECT 1 FROM pg_extension WHERE extname = 'postgis' AND extversion LIKE %s",
                ["3.5.%"],
            )
            return bool(cursor.fetchone())
    except (DatabaseError, UnsafeEnvironment):
        return False


def live(request):
    if request.method != "GET":
        return method_not_allowed(request)
    return JsonResponse({"status": "ok"})


def ready(request):
    if request.method != "GET":
        return method_not_allowed(request)
    if not read_health():
        response = api_error(
            request,
            503,
            "dependency_unavailable",
            "Service unavailable.",
            retryable=True,
        )
        response["Retry-After"] = "3"
        return response
    return JsonResponse({"status": "ok"})


def method_not_allowed(request):
    response = api_error(request, 405, "method_not_allowed", "Use GET.")
    response["Allow"] = "GET"
    return response
