"""Paginação da Pluggy: por página (contas, investimentos) e por cursor (transações v2)."""

from collections.abc import Awaitable, Callable
from typing import Any

from fine_api.models.pluggy_http import JsonObject, result_rows

Getter = Callable[[str, dict[str, Any]], Awaitable[JsonObject]]

PAGE_SIZE = 500
# Teto de segurança contra laço infinito se a Pluggy repetir cursor ou página.
MAX_PAGES = 200


async def fetch_pages(get: Getter, path: str, params: dict[str, Any]) -> list[JsonObject]:
    rows: list[JsonObject] = []
    for page in range(1, MAX_PAGES + 1):
        body = await get(path, {**params, "page": page, "pageSize": PAGE_SIZE})
        rows += result_rows(body)
        if page >= int(body.get("totalPages") or 1):
            break
    return rows


async def fetch_cursor(get: Getter, path: str, params: dict[str, Any]) -> list[JsonObject]:
    rows: list[JsonObject] = []
    query = dict(params)
    for _ in range(MAX_PAGES):
        body = await get(path, query)
        rows += result_rows(body)
        cursor = body.get("next")
        if not cursor:
            break
        query = {**params, "cursor": cursor}
    return rows
