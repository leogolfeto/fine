"""Caso de uso: listar os investimentos de um item no modelo do Fine."""

from fine_api.models.investment import Investment
from fine_api.models.pluggy_client import PluggyClient
from fine_api.models.pluggy_http import map_rows


async def list_investments(client: PluggyClient, item_id: str) -> list[Investment]:
    return map_rows(Investment.from_pluggy, await client.investments(item_id))
