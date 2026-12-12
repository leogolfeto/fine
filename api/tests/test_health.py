"""Testes de comportamento: entrada HTTP -> saída HTTP."""

from fastapi.testclient import TestClient

from fine_api.app import API_VERSION, create_app


def test_health_reports_service_up_with_current_version() -> None:
    client = TestClient(create_app())

    response = client.get("/health")

    assert response.status_code == 200
    assert response.json() == {"status": "ok", "version": API_VERSION}
