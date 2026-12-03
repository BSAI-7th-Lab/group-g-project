"""System routes for API root information and service health checks."""

from fastapi import APIRouter, Depends, status

from app.core.config import Settings, get_settings
from app.schemas.common import HealthResponse, RootResponse
from app.services.health_service import get_health_status, get_root_info

router = APIRouter(tags=["System"])


@router.get(
    "/",
    response_model=RootResponse,
    status_code=status.HTTP_200_OK,
    summary="API Root",
    description="Returns basic service information and helpful endpoint links.",
)
async def read_root(
    settings: Settings = Depends(get_settings),
) -> RootResponse:
    """Return welcome metadata for the Makeup Class Finder API."""
    return get_root_info(settings)


@router.get(
    "/health",
    response_model=HealthResponse,
    status_code=status.HTTP_200_OK,
    summary="Health Check",
    description="Returns application health status and database readiness.",
)
async def health_check(
    settings: Settings = Depends(get_settings),
) -> HealthResponse:
    """Verify that the FastAPI service is running properly."""
    return get_health_status(settings)
