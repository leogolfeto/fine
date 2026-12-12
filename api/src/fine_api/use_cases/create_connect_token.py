"""Caso de uso: gerar o token que o app usa para abrir o Pluggy Connect."""

from fine_api.models.pluggy_client import PluggyClient


async def create_connect_token(client: PluggyClient, item_id: str | None) -> str:
    return await client.create_connect_token(item_id)
