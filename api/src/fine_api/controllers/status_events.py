"""Controller: canal SSE de status da conexão."""

from collections.abc import AsyncIterator

from fastapi import APIRouter, Request
from fastapi.sse import EventSourceResponse, ServerSentEvent

from fine_api.use_cases.stream_server_time import stream_server_time
from fine_api.views.status_event import to_status_event

router = APIRouter()


@router.get("/events/status", response_class=EventSourceResponse)
async def get_status_events(request: Request) -> AsyncIterator[ServerSentEvent]:
    async for server_time in stream_server_time(request.app.state.status_interval_seconds):
        yield to_status_event(server_time)
