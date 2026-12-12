"""Integração com o sandbox da Pluggy (conector "Pluggy Bank", dados fictícios).

Só roda com PLUGGY_CLIENT_ID e PLUGGY_CLIENT_SECRET no ambiente. O item é criado e removido
aqui, no sandbox: o código da API em si só faz leitura.
"""

import asyncio
import os
from collections.abc import AsyncGenerator
from contextlib import asynccontextmanager

import httpx2
import pytest

from fine_api.models.pluggy_client import DEFAULT_BASE_URL, PluggyClient
from fine_api.use_cases.list_accounts import list_accounts
from fine_api.use_cases.list_investments import list_investments
from fine_api.use_cases.list_transactions import list_transactions

pytestmark = pytest.mark.integration

CONNECTOR_NAME = "Pluggy Bank"
SANDBOX_LOGIN = {"user": "user-ok", "password": "password-ok"}
POLL_SECONDS = 3
MAX_POLLS = 40


async def wait_until_updated(http: httpx2.AsyncClient, item_id: str) -> None:
    for _ in range(MAX_POLLS):
        item = (await http.get(f"/items/{item_id}")).json()
        if item["status"] == "UPDATED":
            return
        assert item["status"] == "UPDATING", f"item em estado inesperado: {item['status']}"
        await asyncio.sleep(POLL_SECONDS)
    pytest.fail("o item do sandbox não atualizou a tempo")


@asynccontextmanager
async def sandbox_item() -> AsyncGenerator[str]:
    base_url = os.environ.get("PLUGGY_BASE_URL", DEFAULT_BASE_URL)
    async with httpx2.AsyncClient(base_url=base_url, timeout=30) as http:
        auth = await http.post(
            "/auth",
            json={
                "clientId": os.environ["PLUGGY_CLIENT_ID"],
                "clientSecret": os.environ["PLUGGY_CLIENT_SECRET"],
            },
        )
        http.headers["X-API-KEY"] = auth.json()["apiKey"]
        connectors = (await http.get("/connectors", params={"sandbox": "true"})).json()
        connector = next(c for c in connectors["results"] if c["name"] == CONNECTOR_NAME)
        created = await http.post(
            "/items", json={"connectorId": connector["id"], "parameters": SANDBOX_LOGIN}
        )
        item_id = created.json()["id"]
        try:
            await wait_until_updated(http, item_id)
            yield item_id
        finally:
            await http.delete(f"/items/{item_id}")


def test_authenticates_and_creates_connect_token() -> None:
    async def scenario() -> str:
        client = PluggyClient()
        try:
            return await client.create_connect_token(None)
        finally:
            await client.aclose()

    assert asyncio.run(scenario())


def test_reads_accounts_transactions_and_investments_of_pluggy_bank() -> None:
    async def scenario() -> tuple[int, int, int]:
        client = PluggyClient()
        try:
            async with sandbox_item() as item_id:
                accounts = await list_accounts(client, item_id)
                transactions = await list_transactions(client, item_id)
                investments = await list_investments(client, item_id)
                return len(accounts), len(transactions), len(investments)
        finally:
            await client.aclose()

    accounts, transactions, investments = asyncio.run(scenario())

    assert accounts > 0
    assert transactions > 0
    assert investments >= 0
