"""Testes de comportamento do canal SSE: requisição ASGI -> mensagens enviadas.

O TestClient aguarda o fim da resposta, o que nunca acontece em um stream infinito;
por isso o teste fala ASGI direto e simula o cliente que lê e depois desconecta.
"""

import asyncio
import json
import time
from datetime import UTC, datetime

from fastapi.testclient import TestClient
from starlette.types import Message, Scope

from fine_api.app import create_app

INTERVAL = 0.05


class StreamClient:
    """Cliente ASGI que lê `events_wanted` eventos `status` e então desconecta."""

    def __init__(self, events_wanted: int) -> None:
        self.events_wanted = events_wanted
        self.start: Message = {}
        self.blocks: list[str] = []
        self.disconnected = asyncio.Event()

    async def receive(self) -> Message:
        await self.disconnected.wait()
        return {"type": "http.disconnect"}

    async def send(self, message: Message) -> None:
        if message["type"] == "http.response.start":
            self.start = message
        elif message.get("body"):
            self.blocks.append(message["body"].decode())
        if len(self.blocks) >= self.events_wanted:
            self.disconnected.set()

    @property
    def headers(self) -> dict[str, str]:
        return {k.decode(): v.decode() for k, v in self.start["headers"]}

    @property
    def payloads(self) -> list[dict[str, str]]:
        lines = [line for block in self.blocks for line in block.splitlines()]
        return [json.loads(x.removeprefix("data:")) for x in lines if x.startswith("data:")]


async def open_stream(events_wanted: int) -> StreamClient:
    app = create_app(status_interval_seconds=INTERVAL)
    scope: Scope = {
        "type": "http",
        "method": "GET",
        "path": "/events/status",
        "headers": [],
        "query_string": b"",
        "http_version": "1.1",
        "scheme": "http",
        "server": ("test", 80),
        "client": ("test", 1),
        "root_path": "",
        "app": app,
    }
    client = StreamClient(events_wanted)
    await asyncio.wait_for(app(scope, client.receive, client.send), timeout=5)
    return client


def test_stream_answers_200_as_event_stream() -> None:
    client = asyncio.run(open_stream(1))

    assert client.start["status"] == 200
    assert client.headers["content-type"].startswith("text/event-stream")


def test_first_event_is_named_status_with_utc_server_time() -> None:
    before = datetime.now(UTC)

    client = asyncio.run(open_stream(1))

    assert "event: status" in client.blocks[0]
    server_time = client.payloads[0]["server_time"]
    assert server_time.endswith("Z")
    assert datetime.fromisoformat(server_time) >= before


def test_events_keep_coming_at_the_configured_interval() -> None:
    started = time.monotonic()

    client = asyncio.run(open_stream(3))

    times = [p["server_time"] for p in client.payloads]
    assert len(times) >= 3
    assert times == sorted(times)
    assert time.monotonic() - started >= 2 * INTERVAL


def test_client_disconnect_ends_the_stream_without_error() -> None:
    client = asyncio.run(open_stream(1))

    assert client.disconnected.is_set()


def test_cors_allows_expo_web_origin_for_get_and_post_only() -> None:
    client = TestClient(create_app())

    response = client.options(
        "/health",
        headers={"Origin": "http://localhost:8081", "Access-Control-Request-Method": "GET"},
    )

    assert response.headers["access-control-allow-origin"] == "http://localhost:8081"
    assert response.headers["access-control-allow-methods"] == "GET, POST"


def test_cors_preflight_accepts_headers_sent_by_the_sse_client() -> None:
    client = TestClient(create_app())

    response = client.options(
        "/events/status",
        headers={
            "Origin": "http://localhost:8081",
            "Access-Control-Request-Method": "GET",
            "Access-Control-Request-Headers": "cache-control,x-requested-with",
        },
    )

    assert response.status_code == 200
    assert response.headers["access-control-allow-origin"] == "http://localhost:8081"
