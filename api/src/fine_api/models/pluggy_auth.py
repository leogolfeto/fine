"""Autenticação na Pluggy: credenciais só do ambiente, apiKey só em memória."""

import asyncio
import os
from collections.abc import Callable

import httpx2

from fine_api.models.api_error import AUTH_FAILED, NOT_CONFIGURED, ApiError
from fine_api.models.pluggy_http import check_response, json_object, send, text_field

# A apiKey vale 2 h; renova 5 min antes.
KEY_TTL_SECONDS = 2 * 60 * 60 - 5 * 60


class PluggyAuth:
    def __init__(self, http: httpx2.AsyncClient, clock: Callable[[], float]) -> None:
        self._http = http
        self._clock = clock
        self._key: str | None = None
        self._expires_at = 0.0
        self._lock = asyncio.Lock()

    async def api_key(self) -> str:
        async with self._lock:
            key = self._key
            if key is None or self._clock() >= self._expires_at:
                key = await self._authenticate()
                self._key = key
                self._expires_at = self._clock() + KEY_TTL_SECONDS
            return key

    def invalidate(self) -> None:
        self._key = None

    async def _authenticate(self) -> str:
        client_id = os.environ.get("PLUGGY_CLIENT_ID")
        client_secret = os.environ.get("PLUGGY_CLIENT_SECRET")
        if not client_id or not client_secret:
            raise ApiError(NOT_CONFIGURED)
        credentials = {"clientId": client_id, "clientSecret": client_secret}
        response = await send(self._http, "POST", "/auth", json=credentials)
        check_response(response, AUTH_FAILED)
        return text_field(json_object(response), "apiKey")
