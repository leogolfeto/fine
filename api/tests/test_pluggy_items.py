"""GET /pluggy/items/{id}/accounts|transactions|investments no modelo do Fine."""

from typing import Any

from fastapi.testclient import TestClient

from pluggy_fakes import FakePluggy

ITEM = "item-1"


def account(account_id: str, kind: str = "BANK") -> dict[str, Any]:
    return {
        "id": account_id,
        "type": kind,
        "subtype": "CHECKING_ACCOUNT",
        "name": "Conta Corrente",
        "marketingName": None,
        "balance": 1234.5,
        "currencyCode": "BRL",
        "itemId": ITEM,
    }


def transaction(tx_id: str, account_id: str, kind: str = "DEBIT") -> dict[str, Any]:
    return {
        "id": tx_id,
        "accountId": account_id,
        "date": "2026-03-10T00:00:00.000Z",
        "description": "Mercado",
        "amount": -89.9 if kind == "DEBIT" else 89.9,
        "currencyCode": "BRL",
        "type": kind,
        "status": "POSTED",
    }


def investment(inv_id: str, kind: str) -> dict[str, Any]:
    return {"id": inv_id, "type": kind, "name": "CDB", "balance": 1000, "currencyCode": "BRL"}


def test_lists_accounts_from_all_pages_in_fine_model(
    api: TestClient, fake_pluggy: FakePluggy
) -> None:
    fake_pluggy.items[ITEM] = "UPDATED"
    fake_pluggy.accounts[ITEM] = [[account("a1")], [account("a2", "CREDIT")]]

    response = api.get(f"/pluggy/items/{ITEM}/accounts")

    assert response.status_code == 200
    accounts = response.json()["accounts"]
    assert accounts[0] == {
        "id": "a1",
        "kind": "bank",
        "name": "Conta Corrente",
        "balance": "1234.5",
        "currency": "BRL",
    }
    assert [(a["id"], a["kind"]) for a in accounts] == [("a1", "bank"), ("a2", "credit")]


def test_lists_transactions_of_every_account_following_the_cursor(
    api: TestClient, fake_pluggy: FakePluggy
) -> None:
    fake_pluggy.items[ITEM] = "UPDATED"
    fake_pluggy.accounts[ITEM] = [[account("a1"), account("a2")]]
    fake_pluggy.transactions["a1"] = [
        [transaction("t1", "a1")],
        [transaction("t2", "a1", "CREDIT")],
        [transaction("t3", "a1")],
    ]
    fake_pluggy.transactions["a2"] = [[transaction("t4", "a2")]]

    response = api.get(f"/pluggy/items/{ITEM}/transactions")

    transactions = response.json()["transactions"]
    assert [t["id"] for t in transactions] == ["t1", "t2", "t3", "t4"]
    assert transactions[0] == {
        "id": "t1",
        "account_id": "a1",
        "date": "2026-03-10",
        "description": "Mercado",
        "amount": "89.9",
        "currency": "BRL",
        "direction": "debit",
    }
    assert transactions[1]["direction"] == "credit"


def test_lists_investments_and_maps_unknown_kind_to_other(
    api: TestClient, fake_pluggy: FakePluggy
) -> None:
    fake_pluggy.items[ITEM] = "UPDATED"
    fake_pluggy.investments[ITEM] = [
        [investment("i1", "FIXED_INCOME")],
        [investment("i2", "NOVO_TIPO")],
    ]

    response = api.get(f"/pluggy/items/{ITEM}/investments")

    investments = response.json()["investments"]
    assert investments[0] == {
        "id": "i1",
        "kind": "fixed_income",
        "name": "CDB",
        "value": "1000",
        "currency": "BRL",
    }
    assert investments[1]["kind"] == "other"


def test_item_without_data_returns_empty_lists(api: TestClient, fake_pluggy: FakePluggy) -> None:
    fake_pluggy.items[ITEM] = "UPDATED"

    assert api.get(f"/pluggy/items/{ITEM}/accounts").json() == {"accounts": []}
    assert api.get(f"/pluggy/items/{ITEM}/transactions").json() == {"transactions": []}
    assert api.get(f"/pluggy/items/{ITEM}/investments").json() == {"investments": []}


def test_unknown_item_returns_not_found_without_raw_response(api: TestClient) -> None:
    response = api.get("/pluggy/items/inexistente/accounts")

    assert response.status_code == 404
    assert response.json()["error"] == "item_not_found"
    assert "not found" not in response.text


def test_expired_consent_is_a_state_not_a_generic_failure(
    api: TestClient, fake_pluggy: FakePluggy
) -> None:
    fake_pluggy.items[ITEM] = "LOGIN_ERROR"

    response = api.get(f"/pluggy/items/{ITEM}/transactions")

    assert response.status_code == 409
    assert response.json()["error"] == "item_unavailable"


def test_responses_carry_only_fine_fields(api: TestClient, fake_pluggy: FakePluggy) -> None:
    fake_pluggy.items[ITEM] = "UPDATED"
    fake_pluggy.accounts[ITEM] = [[account("a1")]]
    fake_pluggy.transactions["a1"] = [[transaction("t1", "a1")]]

    accounts = api.get(f"/pluggy/items/{ITEM}/accounts").json()["accounts"][0]
    txs = api.get(f"/pluggy/items/{ITEM}/transactions").json()["transactions"][0]

    assert set(accounts) == {"id", "kind", "name", "balance", "currency"}
    assert set(txs) == {
        "id",
        "account_id",
        "date",
        "description",
        "amount",
        "currency",
        "direction",
    }


def test_malformed_pluggy_data_becomes_standard_error(
    api: TestClient, fake_pluggy: FakePluggy
) -> None:
    fake_pluggy.items[ITEM] = "UPDATED"
    fake_pluggy.accounts[ITEM] = [[{"id": "a1"}]]

    response = api.get(f"/pluggy/items/{ITEM}/accounts")

    assert response.status_code == 502
    assert response.json()["error"] == "pluggy_unavailable"
