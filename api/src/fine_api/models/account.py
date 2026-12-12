"""Model: conta ou cartão do usuário, no formato do Fine."""

from decimal import Decimal
from typing import Literal

from pydantic import BaseModel

from fine_api.models.pluggy_http import JsonObject


class Account(BaseModel):
    id: str
    kind: Literal["bank", "credit"]
    name: str
    balance: Decimal
    currency: str

    @classmethod
    def from_pluggy(cls, raw: JsonObject) -> "Account":
        return cls.model_validate(
            {
                "id": raw["id"],
                "kind": str(raw["type"]).lower(),
                "name": raw.get("marketingName") or raw["name"],
                "balance": Decimal(str(raw["balance"])),
                "currency": raw["currencyCode"],
            }
        )
