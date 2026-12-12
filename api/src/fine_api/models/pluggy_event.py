"""Model: evento de webhook da Pluggy (só os campos que o Fine usa)."""

from pydantic import BaseModel, Field


class PluggyEvent(BaseModel):
    event: str = Field(min_length=1)
    event_id: str = Field(alias="eventId", min_length=1)
    item_id: str | None = Field(default=None, alias="itemId")
