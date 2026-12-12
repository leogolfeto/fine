"""Model: horário do servidor num instante."""

from datetime import UTC, datetime

from pydantic import BaseModel, Field


class ServerTime(BaseModel):
    server_time: datetime = Field(default_factory=lambda: datetime.now(UTC))
