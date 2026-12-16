import json
import logging
from pathlib import Path
from uuid import UUID

import pytest
from django.test import Client
from django.urls import path

from config import urls


def validate_fixture(request):
    request.GET.get("proof")
    raise AssertionError("Django should reject the query before the view reads it.")


urlpatterns = [*urls.urlpatterns, path("validation-fixture/", validate_fixture)]
handler400 = urls.handler400
handler404 = urls.handler404


@pytest.mark.parametrize(
    ("path", "route"),
    [
        ("/api/v1/health/live/", "API-001"),
        ("/api/v1/health/ready/", "API-002"),
    ],
)
def test_success_contract(monkeypatch, path, route):
    monkeypatch.setattr("common.health.read_health", lambda: True)
    response = Client().get(path)
    contract = json.loads(
        (Path(__file__).resolve().parents[2] / "contracts/openapi.yaml").read_text()
    )
    operation = contract["paths"][path]["get"]
    assert response.status_code == 200
    assert operation["operationId"] == route
    schema = contract["components"]["schemas"][route + "Result"]
    assert set(response.json()) == set(schema["required"])
    assert response.json()["status"] in schema["properties"]["status"]["enum"]


def test_dependency_failure(monkeypatch):
    monkeypatch.setattr("common.health.read_health", lambda: False)
    client = Client()
    assert client.get("/api/v1/health/live/").status_code == 200
    response = client.get("/api/v1/health/ready/")
    assert response.status_code == 503
    assert response.json()["retryable"] is True
    assert response.headers["Retry-After"] == "3"


@pytest.mark.parametrize(
    ("path", "status", "code"),
    [
        ("/not-found/?proof=never-log-this", 404, "not_found"),
        ("/validation-fixture/?proof=never-log-this&extra=1", 400, "invalid_request"),
    ],
)
def test_error_correlation_and_redaction(caplog, settings, path, status, code):
    settings.ROOT_URLCONF = __name__
    settings.DATA_UPLOAD_MAX_NUMBER_FIELDS = 1
    caplog.set_level("INFO", logger="resqbridge.http")
    logger = logging.getLogger("resqbridge.http")
    logger.addHandler(caplog.handler)
    try:
        response = Client().get(path)
    finally:
        logger.removeHandler(caplog.handler)
    assert response.status_code == status
    assert response.json()["code"] == code
    request_id = response.json()["request_id"]
    assert UUID(request_id)
    assert response.headers["X-Request-ID"] == request_id
    assert f"request_id={request_id} status={status}" in caplog.text
    assert "never-log-this" not in caplog.text


def test_health_disallows_writes():
    assert Client().post("/api/v1/health/live/").status_code == 405
