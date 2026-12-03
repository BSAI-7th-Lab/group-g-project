"""Service functions for root metadata and health checks."""

from datetime import datetime, timezone

from app.core.config import Settings
from app.core.database import check_db_connection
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
    """Build application and database-connectivity status for health checks."""
    db_connected = check_db_connection()
    db_status = "connected" if db_connected else "unavailable"
    return HealthResponse(
        status="healthy" if db_connected else "degraded",
        service=settings.APP_NAME,
        version=settings.APP_VERSION,
        environment=settings.APP_ENV,
        database=db_status,
        timestamp=datetime.now(timezone.utc),
    )
