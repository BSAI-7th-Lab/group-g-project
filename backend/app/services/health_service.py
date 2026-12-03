"""Service functions for root metadata and health checks."""

from datetime import datetime, timezone

from app.core.config import Settings
from app.schemas.common import HealthResponse, RootResponse


def get_root_info(settings: Settings) -> RootResponse:
    """Build metadata returned by the root API endpoint."""
    return RootResponse(
        message="Welcome to the University Makeup Class Finder API.",
        service=settings.APP_NAME,
        version=settings.APP_VERSION,
        environment=settings.APP_ENV,
        docs_url="/docs",
        health_url="/health",
    )


def get_health_status(settings: Settings) -> HealthResponse:
    """Build application and database-readiness status for health checks."""
    db_status = (
        "configured (sqlite pending schema initialization)"
        if settings.DATABASE_URL.startswith("sqlite")
        else "configured"
    )
    return HealthResponse(
        status="healthy",
        service=settings.APP_NAME,
        version=settings.APP_VERSION,
        environment=settings.APP_ENV,
        database=db_status,
        timestamp=datetime.now(timezone.utc),
    )
