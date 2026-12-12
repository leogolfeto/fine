"""Caso de uso: listar as contas de uma conexão (item) no modelo do Fine."""

from fine_api.models.account import Account
from fine_api.models.pluggy_client import PluggyClient
from fine_api.models.pluggy_http import map_rows


async def list_accounts(client: PluggyClient, item_id: str) -> list[Account]:
    return map_rows(Account.from_pluggy, await client.accounts(item_id))
