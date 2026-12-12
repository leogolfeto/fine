"""Caso de uso: listar as transações de todas as contas de um item no modelo do Fine."""

from fine_api.models.pluggy_client import PluggyClient
from fine_api.models.pluggy_http import map_rows
from fine_api.models.transaction import Transaction


async def list_transactions(client: PluggyClient, item_id: str) -> list[Transaction]:
    return map_rows(Transaction.from_pluggy, await client.transactions(item_id))
