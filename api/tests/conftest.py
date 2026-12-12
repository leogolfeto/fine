"""Configuração comum dos testes.

Testes marcados com `@pytest.mark.integration` chamam o sandbox da Pluggy e só rodam
quando PLUGGY_CLIENT_ID e PLUGGY_CLIENT_SECRET estão definidos (CI e fábrica).
Os demais usam a Pluggy simulada (`fake_pluggy`) e credenciais fictícias.
"""

import os

import pytest
from fastapi.testclient import TestClient

from fine_api.app import create_app
from fine_api.controllers.dependencies import get_pluggy_client
from fine_api.models.pluggy_client import PluggyClient
from pluggy_fakes import Clock, FakePluggy

SANDBOX_CREDENTIALS = ("PLUGGY_CLIENT_ID", "PLUGGY_CLIENT_SECRET")
FAKE_CLIENT_SECRET = "segredo-ficticio-dos-testes"


def has_sandbox_credentials() -> bool:
    return all(os.environ.get(name) for name in SANDBOX_CREDENTIALS)


def pytest_collection_modifyitems(items: list[pytest.Item]) -> None:
    if has_sandbox_credentials():
        return
    skip = pytest.mark.skip(reason="sem credenciais do sandbox da Pluggy")
    for item in items:
        if "integration" in item.keywords:
            item.add_marker(skip)


@pytest.fixture
def fake_pluggy(monkeypatch: pytest.MonkeyPatch) -> FakePluggy:
    monkeypatch.setenv("PLUGGY_CLIENT_ID", "id-ficticio")
    monkeypatch.setenv("PLUGGY_CLIENT_SECRET", FAKE_CLIENT_SECRET)
    for name in ("PLUGGY_WEBHOOK_URL", "PLUGGY_WEBHOOK_SECRET", "PLUGGY_BASE_URL"):
        monkeypatch.delenv(name, raising=False)
    return FakePluggy()


@pytest.fixture
def clock() -> Clock:
    return Clock()


@pytest.fixture
def api(fake_pluggy: FakePluggy, clock: Clock) -> TestClient:
    app = create_app()
    client = PluggyClient(
        transport=fake_pluggy.client_transport(), clock=clock, base_url="https://pluggy.test"
    )
    app.dependency_overrides[get_pluggy_client] = lambda: client
    return TestClient(app)
