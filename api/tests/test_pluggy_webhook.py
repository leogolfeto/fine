"""POST /pluggy/webhook: recebe e registra eventos da Pluggy."""

import logging

import pytest
from fastapi.testclient import TestClient

LOGGER = "fine_api.pluggy_webhook"


@pytest.mark.parametrize("event", ["item/created", "item/updated", "item/error"])
def test_accepts_and_logs_item_events(
    api: TestClient, caplog: pytest.LogCaptureFixture, event: str
) -> None:
    caplog.set_level(logging.INFO, logger=LOGGER)

    response = api.post(
        "/pluggy/webhook",
        json={"event": event, "eventId": "e-1", "itemId": "item-1", "triggeredBy": "CLIENT"},
    )

    assert response.status_code == 200
    assert response.json() == {"received": True}
    assert f"event='{event}' event_id='e-1' item_id='item-1'" in caplog.text
    assert "triggeredBy" not in caplog.text


def test_accepts_unknown_well_formed_event(api: TestClient) -> None:
    response = api.post("/pluggy/webhook", json={"event": "transactions/created", "eventId": "e"})

    assert response.status_code == 200


@pytest.mark.parametrize("body", [{"eventId": "e"}, {"event": "item/updated"}, [1, 2]])
def test_rejects_malformed_event(api: TestClient, body: object) -> None:
    response = api.post("/pluggy/webhook", json=body)

    assert response.status_code == 400
    assert response.json()["error"] == "invalid_event"


def test_rejects_body_that_is_not_json(api: TestClient) -> None:
    response = api.post("/pluggy/webhook", content=b"nao e json")

    assert response.status_code == 400


def test_requires_secret_header_when_configured(
    api: TestClient, monkeypatch: pytest.MonkeyPatch
) -> None:
    monkeypatch.setenv("PLUGGY_WEBHOOK_SECRET", "segredo-do-webhook")
    event = {"event": "item/updated", "eventId": "e", "itemId": "i"}

    assert api.post("/pluggy/webhook", json=event).status_code == 401
    wrong = api.post("/pluggy/webhook", json=event, headers={"X-Webhook-Secret": "errado"})
    assert wrong.status_code == 401
    right = api.post(
        "/pluggy/webhook", json=event, headers={"X-Webhook-Secret": "segredo-do-webhook"}
    )
    assert right.status_code == 200
