"""Controller: webhook da Pluggy (valida a entrada e registra o evento)."""

import hmac
import os
from typing import Annotated

from fastapi import APIRouter, Header, Request
from pydantic import ValidationError

from fine_api.models.api_error import INVALID_EVENT, UNAUTHORIZED, ApiError
from fine_api.models.pluggy_event import PluggyEvent
from fine_api.use_cases.register_pluggy_event import register_pluggy_event
from fine_api.views.pluggy import WebhookResponse

router = APIRouter()


def verify_secret(received: str | None) -> None:
    expected = os.environ.get("PLUGGY_WEBHOOK_SECRET")
    if expected and not hmac.compare_digest((received or "").encode(), expected.encode()):
        raise ApiError(UNAUTHORIZED)


async def parse_event(request: Request) -> PluggyEvent:
    try:
        return PluggyEvent.model_validate(await request.json())
    except (ValueError, ValidationError) as exc:
        raise ApiError(INVALID_EVENT) from exc


@router.post("/pluggy/webhook")
async def post_webhook(
    request: Request,
    x_webhook_secret: Annotated[str | None, Header()] = None,
) -> WebhookResponse:
    verify_secret(x_webhook_secret)
    register_pluggy_event(await parse_event(request))
    return WebhookResponse()
