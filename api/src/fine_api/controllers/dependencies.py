"""Dependências compartilhadas dos controllers (substituíveis nos testes)."""

from fastapi import Request

from fine_api.models.pluggy_client import PluggyClient


def get_pluggy_client(request: Request) -> PluggyClient:
    client: PluggyClient = request.app.state.pluggy_client
    return client
