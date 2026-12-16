import logging
from uuid import uuid4

from django.http import JsonResponse

logger = logging.getLogger("resqbridge.http")


class RequestContext:
    def __init__(self, get_response):
        self.get_response = get_response

    def __call__(self, request):
        request.request_id = str(uuid4())
        response = self.get_response(request)
        response["X-Request-ID"] = request.request_id
        response["Cache-Control"] = "no-store"
        logger.info("request_id=%s status=%d", request.request_id, response.status_code)
        return response


def api_error(request, status, code, message, *, retryable=False):
    return JsonResponse(
        {
            "code": code,
            "message": message,
            "details": [],
            "retryable": retryable,
            "request_id": request.request_id,
        },
        status=status,
    )


def bad_request(request, exception):
    return api_error(request, 400, "invalid_request", "Invalid request.")


def forbidden(request, exception=None, reason=None):
    return api_error(request, 403, "forbidden", "Access denied.")


def not_found(request, exception):
    return api_error(request, 404, "not_found", "Resource not found.")


def server_error(request):
    return api_error(request, 500, "internal_error", "Request failed.")
