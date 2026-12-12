"""Model: credencial temporária (30 min) para o app abrir o Pluggy Connect. Nunca é logada."""

from pydantic import BaseModel


class ConnectToken(BaseModel):
    access_token: str
