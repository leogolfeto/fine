"""View: formato das respostas e dos erros dos endpoints da Pluggy."""

from fastapi import Request
from fastapi.responses import JSONResponse
from pydantic import BaseModel

from fine_api.models.account import Account
from fine_api.models.api_error import UNAVAILABLE, ApiError
from fine_api.models.connect_token import ConnectToken
from fine_api.models.investment import Investment
from fine_api.models.transaction import Transaction


class ErrorResponse(BaseModel):
    error: str
    message: str


class ConnectTokenResponse(BaseModel):
    access_token: str

    @classmethod
    def from_token(cls, token: ConnectToken) -> "ConnectTokenResponse":
        return cls(access_token=token.access_token)


class AccountsResponse(BaseModel):
    accounts: list[Account]


class TransactionsResponse(BaseModel):
    transactions: list[Transaction]


class InvestmentsResponse(BaseModel):
    investments: list[Investment]


class WebhookResponse(BaseModel):
    received: bool = True


def api_error_response(_request: Request, exc: Exception) -> JSONResponse:
    kind = exc.kind if isinstance(exc, ApiError) else UNAVAILABLE
    body = ErrorResponse(error=kind.code, message=kind.message)
    return JSONResponse(status_code=kind.status_code, content=body.model_dump())
