"""Configuração comum dos testes.

Testes marcados com `@pytest.mark.integration` chamam o sandbox da Pluggy e só rodam
quando PLUGGY_CLIENT_ID e PLUGGY_CLIENT_SECRET estão definidos (CI e fábrica).
"""

import os

import pytest

SANDBOX_CREDENTIALS = ("PLUGGY_CLIENT_ID", "PLUGGY_CLIENT_SECRET")


def has_sandbox_credentials() -> bool:
    return all(os.environ.get(name) for name in SANDBOX_CREDENTIALS)


def pytest_collection_modifyitems(items: list[pytest.Item]) -> None:
    if has_sandbox_credentials():
        return
    skip = pytest.mark.skip(reason="sem credenciais do sandbox da Pluggy")
    for item in items:
        if "integration" in item.keywords:
            item.add_marker(skip)
