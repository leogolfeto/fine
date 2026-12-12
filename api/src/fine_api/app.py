"""Monta a aplicação FastAPI e registra os controllers."""

import os
from collections.abc import AsyncGenerator
from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from fine_api.controllers.health import router as health_router
from fine_api.controllers.pluggy_connect import router as pluggy_connect_router
from fine_api.controllers.pluggy_items import router as pluggy_items_router
from fine_api.controllers.pluggy_webhook import router as pluggy_webhook_router
from fine_api.controllers.status_events import router as status_events_router
from fine_api.models.api_error import ApiError
from fine_api.models.pluggy_client import PluggyClient
from fine_api.use_cases.stream_server_time import DEFAULT_INTERVAL_SECONDS
from fine_api.views.pluggy import api_error_response

API_VERSION = "0.1.0"
DEFAULT_CORS_ORIGINS = "http://localhost:8081"
# Cabeçalhos que o react-native-sse envia em toda conexão (exigem preflight no navegador),
# mais o Content-Type dos POSTs em JSON.
CLIENT_HEADERS = ["Cache-Control", "X-Requested-With", "Content-Type"]


def cors_origins() -> list[str]:
    raw = os.environ.get("FINE_CORS_ORIGINS", DEFAULT_CORS_ORIGINS)
    return [origin.strip() for origin in raw.split(",") if origin.strip()]


@asynccontextmanager
async def lifespan(app: FastAPI) -> AsyncGenerator[None]:
    yield
    await app.state.pluggy_client.aclose()


def create_app(status_interval_seconds: float = DEFAULT_INTERVAL_SECONDS) -> FastAPI:
    app = FastAPI(title="Fine API", version=API_VERSION, lifespan=lifespan)
    app.state.status_interval_seconds = status_interval_seconds
    app.state.pluggy_client = PluggyClient()
    app.add_exception_handler(ApiError, api_error_response)
    app.add_middleware(
        CORSMiddleware,
        allow_origins=cors_origins(),
        allow_methods=["GET", "POST"],
        allow_headers=CLIENT_HEADERS,
    )
    app.include_router(health_router)
    app.include_router(status_events_router)
    app.include_router(pluggy_connect_router)
    app.include_router(pluggy_items_router)
    app.include_router(pluggy_webhook_router)
    return app
