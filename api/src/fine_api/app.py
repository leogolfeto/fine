"""Monta a aplicação FastAPI e registra os controllers."""

from fastapi import FastAPI

from fine_api.controllers.health import router as health_router

API_VERSION = "0.1.0"


def create_app() -> FastAPI:
    app = FastAPI(title="Fine API", version=API_VERSION)
    app.include_router(health_router)
    return app
