"""POST /pluggy/connect-token: token de conexão para o app."""

import pytest
from fastapi.testclient import TestClient

from pluggy_fakes import FakePluggy


def test_returns_connect_token_without_credentials(api: TestClient) -> None:
    response = api.post("/pluggy/connect-token")

    assert response.status_code == 200
    assert response.json() == {"access_token": "connect-token-simulado"}


def test_forwards_item_id_to_update_an_existing_connection(
    api: TestClient, fake_pluggy: FakePluggy
) -> None:
    api.post("/pluggy/connect-token", json={"item_id": "item-1"})

    assert fake_pluggy.connect_bodies[-1] == {"itemId": "item-1"}


def test_sends_webhook_url_inside_options(
    api: TestClient, fake_pluggy: FakePluggy, monkeypatch: pytest.MonkeyPatch
) -> None:
    monkeypatch.setenv("PLUGGY_WEBHOOK_URL", "https://fine.test/pluggy/webhook")

    api.post("/pluggy/connect-token")

    assert fake_pluggy.connect_bodies[-1] == {
        "options": {"webhookUrl": "https://fine.test/pluggy/webhook"}
    }


def test_pluggy_failure_becomes_standard_error(api: TestClient, fake_pluggy: FakePluggy) -> None:
    fake_pluggy.forced_status["/connect_token"] = 500

    response = api.post("/pluggy/connect-token")

    assert response.status_code == 502
    assert response.json()["error"] == "pluggy_unavailable"
    assert "falha simulada" not in response.text


def test_rate_limit_becomes_standard_error(api: TestClient, fake_pluggy: FakePluggy) -> None:
    fake_pluggy.forced_status["/connect_token"] = 429

    response = api.post("/pluggy/connect-token")

    assert response.status_code == 503
    assert response.json()["error"] == "pluggy_rate_limited"


def test_network_failure_becomes_unavailable(api: TestClient, fake_pluggy: FakePluggy) -> None:
    fake_pluggy.network_down = True

    response = api.post("/pluggy/connect-token")

    assert response.status_code == 502
    assert response.json()["error"] == "pluggy_unavailable"
