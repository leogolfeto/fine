"""View: formato do evento SSE `status`."""

from fastapi.sse import ServerSentEvent
from pydantic import BaseModel

from fine_api.models.server_time import ServerTime


class StatusEventData(BaseModel):
    server_time: str

    @classmethod
    def from_server_time(cls, value: ServerTime) -> "StatusEventData":
        return cls(server_time=value.server_time.isoformat().replace("+00:00", "Z"))


def to_status_event(value: ServerTime) -> ServerSentEvent:
    return ServerSentEvent(data=StatusEventData.from_server_time(value), event="status")
