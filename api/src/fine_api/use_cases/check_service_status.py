"""Caso de uso: informar se o serviço está no ar e em qual versão."""

from fine_api.models.service_status import ServiceStatus


def check_service_status(version: str) -> ServiceStatus:
    return ServiceStatus(status="ok", version=version)
