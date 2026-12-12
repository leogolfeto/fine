"""Model: lançamento de uma conta, no formato do Fine."""

from datetime import date
from decimal import Decimal
from typing import Literal

from pydantic import BaseModel

from fine_api.models.pluggy_http import JsonObject


class Transaction(BaseModel):
    id: str
    account_id: str
    date: date
    description: str
    amount: Decimal
    currency: str
    direction: Literal["credit", "debit"]

    @classmethod
    def from_pluggy(cls, raw: JsonObject) -> "Transaction":
        return cls.model_validate(
            {
                "id": raw["id"],
                "account_id": raw["accountId"],
                "date": date.fromisoformat(str(raw["date"])[:10]),
                "description": raw["description"],
                # A Pluggy pode mandar débito com sinal negativo; o sinal fica em `direction`.
                "amount": abs(Decimal(str(raw["amount"]))),
                "currency": raw["currencyCode"],
                "direction": str(raw["type"]).lower(),
            }
        )
