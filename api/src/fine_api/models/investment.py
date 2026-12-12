"""Model: posição de investimento do usuário, no formato do Fine."""

from decimal import Decimal
from typing import Literal

from pydantic import BaseModel

from fine_api.models.pluggy_http import JsonObject

KNOWN_KINDS = frozenset({"fixed_income", "equity", "etf", "mutual_fund", "coe", "security"})


class Investment(BaseModel):
    id: str
    kind: Literal["fixed_income", "equity", "etf", "mutual_fund", "coe", "security", "other"]
    name: str
    value: Decimal
    currency: str

    @classmethod
    def from_pluggy(cls, raw: JsonObject) -> "Investment":
        kind = str(raw.get("type", "")).lower()
        return cls.model_validate(
            {
                "id": raw["id"],
                "kind": kind if kind in KNOWN_KINDS else "other",
                "name": raw["name"],
                "value": Decimal(str(raw["balance"])),
                "currency": raw["currencyCode"],
            }
        )
