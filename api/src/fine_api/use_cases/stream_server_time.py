"""Caso de uso: emitir o horário do servidor logo na abertura e a cada intervalo."""

import asyncio
from collections.abc import AsyncIterator

from fine_api.models.server_time import ServerTime

DEFAULT_INTERVAL_SECONDS = 5.0


async def stream_server_time(
    interval_seconds: float = DEFAULT_INTERVAL_SECONDS,
) -> AsyncIterator[ServerTime]:
    while True:
        yield ServerTime()
        await asyncio.sleep(interval_seconds)
