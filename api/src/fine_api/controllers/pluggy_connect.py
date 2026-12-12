"""Controller: token de conexão para o Pluggy Connect."""

from typing import Annotated

from fastapi import APIRouter, Depends
from pydantic import BaseModel

from fine_api.controllers.dependencies import get_pluggy_client
from fine_api.models.connect_token import ConnectToken
from fine_api.models.pluggy_client import PluggyClient
from fine_api.use_cases.create_connect_token import create_connect_token
from fine_api.views.pluggy import ConnectTokenResponse

router = APIRouter()


class ConnectTokenRequest(BaseModel):
    item_id: str | None = None


@router.post("/pluggy/connect-token")
async def post_connect_token(
    client: Annotated[PluggyClient, Depends(get_pluggy_client)],
    body: ConnectTokenRequest | None = None,
) -> ConnectTokenResponse:
    item_id = body.item_id if body else None
    token = ConnectToken(access_token=await create_connect_token(client, item_id))
    return ConnectTokenResponse.from_token(token)
