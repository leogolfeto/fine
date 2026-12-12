"""Controller: leitura de contas, transações e investimentos de um item da Pluggy."""

from typing import Annotated

from fastapi import APIRouter, Depends

from fine_api.controllers.dependencies import get_pluggy_client
from fine_api.models.pluggy_client import PluggyClient
from fine_api.use_cases.list_accounts import list_accounts
from fine_api.use_cases.list_investments import list_investments
from fine_api.use_cases.list_transactions import list_transactions
from fine_api.views.pluggy import AccountsResponse, InvestmentsResponse, TransactionsResponse

router = APIRouter(prefix="/pluggy/items/{item_id}")

Client = Annotated[PluggyClient, Depends(get_pluggy_client)]


@router.get("/accounts")
async def get_accounts(item_id: str, client: Client) -> AccountsResponse:
    return AccountsResponse(accounts=await list_accounts(client, item_id))


@router.get("/transactions")
async def get_transactions(item_id: str, client: Client) -> TransactionsResponse:
    return TransactionsResponse(transactions=await list_transactions(client, item_id))


@router.get("/investments")
async def get_investments(item_id: str, client: Client) -> InvestmentsResponse:
    return InvestmentsResponse(investments=await list_investments(client, item_id))
