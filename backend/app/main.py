"""FastAPI application entry point for the University Makeup Class Finder."""

import logging
from contextlib import asynccontextmanager
from typing import AsyncIterator

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.core.config import get_settings
from app.core.database import init_db
from app.core.exceptions import register_exception_handlers
from app.routers import (
    academic_router,
    bookings_router,
    rooms_router,
    system_router,
    timetables_router,
)

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s | %(levelname)s | %(name)s | %(message)s",
)
logger = logging.getLogger(__name__)


@asynccontextmanager
async def lifespan(app: FastAPI) -> AsyncIterator[None]:
    """Application startup and shutdown lifecycle hook."""
    settings = get_settings()
    logger.info("Starting %s (env=%s)", settings.APP_NAME, settings.APP_ENV)
    if settings.AUTO_CREATE_TABLES:
        init_db()
        logger.info("Database initialized successfully.")
    yield
    logger.info("Shutting down %s", settings.APP_NAME)


def create_app() -> FastAPI:
    """Create and configure the FastAPI application instance."""
    settings = get_settings()

    application = FastAPI(
        title=settings.APP_NAME,
        description=settings.APP_DESCRIPTION,
        version=settings.APP_VERSION,
        debug=settings.DEBUG,
        lifespan=lifespan,
    )

    application.add_middleware(
        CORSMiddleware,
        allow_origins=settings.CORS_ORIGINS,
        allow_credentials=True,
        allow_methods=["*"],
        allow_headers=["*"],
    )

    register_exception_handlers(application)
    application.include_router(system_router)
    application.include_router(rooms_router, prefix=settings.API_V1_PREFIX)
    application.include_router(academic_router, prefix=settings.API_V1_PREFIX)
    application.include_router(timetables_router, prefix=settings.API_V1_PREFIX)
    application.include_router(bookings_router, prefix=settings.API_V1_PREFIX)

    return application


app = create_app()
