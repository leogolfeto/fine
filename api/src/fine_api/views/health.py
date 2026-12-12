"""View: formato da resposta de saúde do serviço."""

from pydantic import BaseModel

from fine_api.models.service_status import ServiceStatus


class HealthResponse(BaseModel):
    status: str
    version: str

    @classmethod
    def from_status(cls, service_status: ServiceStatus) -> "HealthResponse":
        return cls(status=service_status.status, version=service_status.version)
