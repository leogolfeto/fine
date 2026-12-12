"""Monta a aplicação FastAPI e registra os controllers."""

import os

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from fine_api.controllers.health import router as health_router
from fine_api.controllers.status_events import router as status_events_router
from fine_api.use_cases.stream_server_time import DEFAULT_INTERVAL_SECONDS

API_VERSION = "0.1.0"
DEFAULT_CORS_ORIGINS = "http://localhost:8081"
# Cabeçalhos que o react-native-sse envia em toda conexão (exigem preflight no navegador).
SSE_CLIENT_HEADERS = ["Cache-Control", "X-Requested-With"]


def cors_origins() -> list[str]:
    raw = os.environ.get("FINE_CORS_ORIGINS", DEFAULT_CORS_ORIGINS)
    return [origin.strip() for origin in raw.split(",") if origin.strip()]


def create_app(status_interval_seconds: float = DEFAULT_INTERVAL_SECONDS) -> FastAPI:
    app = FastAPI(title="Fine API", version=API_VERSION)
    app.state.status_interval_seconds = status_interval_seconds
    app.add_middleware(
        CORSMiddleware,
        allow_origins=cors_origins(),
        allow_methods=["GET"],
        allow_headers=SSE_CLIENT_HEADERS,
    )
    app.include_router(health_router)
    app.include_router(status_events_router)
    return app
