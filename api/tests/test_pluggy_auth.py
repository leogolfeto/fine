"""Autenticação na Pluggy, exercitada pelo endpoint POST /pluggy/connect-token."""

import pytest
from fastapi.testclient import TestClient

from conftest import FAKE_CLIENT_SECRET
from pluggy_fakes import Clock, FakePluggy

TWO_HOURS = 2 * 60 * 60


def test_reuses_authorization_while_valid(api: TestClient, fake_pluggy: FakePluggy) -> None:
    assert api.post("/pluggy/connect-token").status_code == 200
    assert api.post("/pluggy/connect-token").status_code == 200

    assert fake_pluggy.auth_calls == 1


def test_authenticates_again_after_expiry(
    api: TestClient, fake_pluggy: FakePluggy, clock: Clock
) -> None:
    api.post("/pluggy/connect-token")
    clock.now = TWO_HOURS

    response = api.post("/pluggy/connect-token")

    assert response.status_code == 200
    assert fake_pluggy.auth_calls == 2


def test_renews_transparently_when_pluggy_rejects_the_key(
    api: TestClient, fake_pluggy: FakePluggy
) -> None:
    api.post("/pluggy/connect-token")
    fake_pluggy.revoke_keys()

    response = api.post("/pluggy/connect-token")

    assert response.status_code == 200
    assert fake_pluggy.auth_calls == 2


def test_missing_credentials_return_not_configured(
    api: TestClient, monkeypatch: pytest.MonkeyPatch
) -> None:
    monkeypatch.delenv("PLUGGY_CLIENT_ID")

    response = api.post("/pluggy/connect-token")

    assert response.status_code == 503
    assert response.json()["error"] == "pluggy_not_configured"


def test_rejected_credentials_return_auth_failed_without_leaking_secret(
    api: TestClient, fake_pluggy: FakePluggy
) -> None:
    fake_pluggy.reject_credentials = True

    response = api.post("/pluggy/connect-token")

    assert response.status_code == 503
    assert response.json()["error"] == "pluggy_auth_failed"
    assert FAKE_CLIENT_SECRET not in response.text
    assert "id-ficticio" not in response.text
