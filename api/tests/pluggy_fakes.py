"""Pluggy simulada na borda HTTP (httpx2.MockTransport): sem rede, sem credenciais reais."""

import json
from collections.abc import Callable
from typing import Any

import httpx2

Rows = list[dict[str, Any]]


class Clock:
    def __init__(self) -> None:
        self.now = 0.0

    def __call__(self) -> float:
        return self.now


class FakePluggy:
    def __init__(self) -> None:
        self.auth_calls = 0
        self.valid_key: str | None = None
        self.calls: list[str] = []
        self.connect_bodies: list[dict[str, Any]] = []
        self.items: dict[str, str] = {}
        self.accounts: dict[str, list[Rows]] = {}
        self.investments: dict[str, list[Rows]] = {}
        self.transactions: dict[str, list[Rows]] = {}
        self.forced_status: dict[str, int] = {}
        self.network_down = False
        self.reject_credentials = False

    def client_transport(self) -> httpx2.MockTransport:
        return httpx2.MockTransport(self.handler)

    def revoke_keys(self) -> None:
        self.valid_key = None

    def handler(self, request: httpx2.Request) -> httpx2.Response:
        if self.network_down:
            raise httpx2.ConnectError("rede fora do ar")
        return self._answer(request)

    def _answer(self, request: httpx2.Request) -> httpx2.Response:
        self.calls.append(f"{request.method} {request.url.path}")
        if request.url.path == "/auth":
            return self._auth()
        if request.headers.get("X-API-KEY") != self.valid_key:
            return httpx2.Response(401, json={"message": "invalid"})
        forced = self.forced_status.get(request.url.path)
        if forced:
            return httpx2.Response(forced, json={"message": "falha simulada"})
        return self._route(request)

    def _auth(self) -> httpx2.Response:
        self.auth_calls += 1
        if self.reject_credentials:
            return httpx2.Response(401, json={"message": "invalid credentials"})
        self.valid_key = f"key-{self.auth_calls}"
        return httpx2.Response(200, json={"apiKey": self.valid_key})

    def _route(self, request: httpx2.Request) -> httpx2.Response:
        path = request.url.path
        if path.startswith("/items/"):
            return self._item(path.rsplit("/", 1)[1])
        routes: dict[str, Callable[[httpx2.Request], httpx2.Response]] = {
            "/connect_token": self._connect_token,
            "/accounts": lambda r: self._pages(self.accounts, "itemId", r),
            "/investments": lambda r: self._pages(self.investments, "itemId", r),
            "/v2/transactions": self._cursor_pages,
        }
        return routes[path](request)

    def _item(self, item_id: str) -> httpx2.Response:
        if item_id not in self.items:
            return httpx2.Response(404, json={"message": "not found"})
        return httpx2.Response(200, json={"id": item_id, "status": self.items[item_id]})

    def _connect_token(self, request: httpx2.Request) -> httpx2.Response:
        self.connect_bodies.append(json.loads(request.content or b"{}"))
        return httpx2.Response(200, json={"accessToken": "connect-token-simulado"})

    def _pages(
        self, store: dict[str, list[Rows]], key: str, request: httpx2.Request
    ) -> httpx2.Response:
        pages = store.get(request.url.params[key], [[]])
        page = int(request.url.params.get("page", "1"))
        body = {"page": page, "totalPages": len(pages), "results": pages[page - 1]}
        return httpx2.Response(200, json=body)

    def _cursor_pages(self, request: httpx2.Request) -> httpx2.Response:
        pages = self.transactions.get(request.url.params["accountId"], [[]])
        index = int(request.url.params.get("cursor", "0"))
        following = str(index + 1) if index + 1 < len(pages) else None
        return httpx2.Response(200, json={"results": pages[index], "next": following})
