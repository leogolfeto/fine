"""Cliente da Pluggy (somente leitura): connect token e leitura de contas, transações e
investimentos de um item. Devolve linhas cruas; o mapeamento fica nos modelos do Fine."""

import os
import time
from collections.abc import Callable
from http import HTTPStatus
from typing import Any
from urllib.parse import quote

import httpx2

from fine_api.models.api_error import ITEM_NOT_FOUND, ITEM_UNAVAILABLE, ApiError, ErrorKind
from fine_api.models.pluggy_auth import PluggyAuth
from fine_api.models.pluggy_http import (
    JsonObject,
    check_response,
    json_object,
    send,
    text_field,
)
from fine_api.models.pluggy_pagination import fetch_cursor, fetch_pages

DEFAULT_BASE_URL = "https://api.pluggy.ai"
REQUEST_TIMEOUT_SECONDS = 10.0
# Estados de item em que os dados não podem ser lidos até o usuário reconectar.
BROKEN_ITEM_STATUSES = frozenset({"LOGIN_ERROR", "ERROR"})


def connect_token_body(item_id: str | None) -> JsonObject:
    body: JsonObject = {}
    if item_id:
        body["itemId"] = item_id
    webhook_url = os.environ.get("PLUGGY_WEBHOOK_URL")
    if webhook_url:
        body["options"] = {"webhookUrl": webhook_url}
    return body


class PluggyClient:
    def __init__(
        self,
        transport: httpx2.AsyncBaseTransport | None = None,
        clock: Callable[[], float] = time.monotonic,
        base_url: str | None = None,
    ) -> None:
        url = base_url or os.environ.get("PLUGGY_BASE_URL", DEFAULT_BASE_URL)
        self._http = httpx2.AsyncClient(
            base_url=url, transport=transport, timeout=REQUEST_TIMEOUT_SECONDS
        )
        self._auth = PluggyAuth(self._http, clock)

    async def aclose(self) -> None:
        await self._http.aclose()

    async def create_connect_token(self, item_id: str | None) -> str:
        response = await self._request(
            "POST", "/connect_token", ITEM_NOT_FOUND, json=connect_token_body(item_id)
        )
        return text_field(json_object(response), "accessToken")

    async def accounts(self, item_id: str) -> list[JsonObject]:
        await self._ensure_item_available(item_id)
        return await fetch_pages(self._get, "/accounts", {"itemId": item_id})

    async def investments(self, item_id: str) -> list[JsonObject]:
        await self._ensure_item_available(item_id)
        return await fetch_pages(self._get, "/investments", {"itemId": item_id})

    async def transactions(self, item_id: str) -> list[JsonObject]:
        rows: list[JsonObject] = []
        for account in await self.accounts(item_id):
            params = {"accountId": text_field(account, "id")}
            rows += await fetch_cursor(self._get, "/v2/transactions", params)
        return rows

    async def _ensure_item_available(self, item_id: str) -> None:
        item = await self._get(f"/items/{quote(item_id, safe='')}", {})
        if item.get("status") in BROKEN_ITEM_STATUSES:
            raise ApiError(ITEM_UNAVAILABLE)

    async def _get(self, path: str, params: dict[str, Any]) -> JsonObject:
        return json_object(await self._request("GET", path, ITEM_NOT_FOUND, params=params))

    async def _request(
        self, method: str, path: str, client_error: ErrorKind, **kwargs: Any
    ) -> httpx2.Response:
        response = await self._send(method, path, **kwargs)
        if response.status_code == HTTPStatus.UNAUTHORIZED:
            self._auth.invalidate()
            response = await self._send(method, path, **kwargs)
        check_response(response, client_error)
        return response

    async def _send(self, method: str, path: str, **kwargs: Any) -> httpx2.Response:
        headers = {"X-API-KEY": await self._auth.api_key()}
        return await send(self._http, method, path, headers=headers, **kwargs)
