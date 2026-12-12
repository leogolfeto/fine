"""Controller: rota de saúde do serviço."""

from fastapi import APIRouter, Request

from fine_api.use_cases.check_service_status import check_service_status
from fine_api.views.health import HealthResponse

router = APIRouter()


@router.get("/health")
def get_health(request: Request) -> HealthResponse:
    service_status = check_service_status(version=request.app.version)
    return HealthResponse.from_status(service_status)
