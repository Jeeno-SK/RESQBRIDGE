import json
import logging
from pathlib import Path
from uuid import UUID

import pytest
from django.test import Client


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


def test_error_correlation_and_redaction(caplog):
    caplog.set_level("INFO", logger="resqbridge.http")
    logger = logging.getLogger("resqbridge.http")
    logger.addHandler(caplog.handler)
    try:
        response = Client().get("/not-found/?proof=never-log-this")
    finally:
        logger.removeHandler(caplog.handler)
    assert response.status_code == 404
    request_id = response.json()["request_id"]
    assert UUID(request_id)
    assert response.headers["X-Request-ID"] == request_id
    assert request_id in caplog.text
    assert "never-log-this" not in caplog.text


def test_health_disallows_writes():
    assert Client().post("/api/v1/health/live/").status_code == 405
