"""Application configuration loaded from environment variables."""

import json
from functools import lru_cache
from typing import Annotated, List

from pydantic import field_validator
from pydantic_settings import BaseSettings, NoDecode, SettingsConfigDict


class Settings(BaseSettings):
    """Central settings for the University Makeup Class Finder backend."""

    APP_NAME: str = "University Makeup Class Finder API"
    APP_DESCRIPTION: str = (
        "Backend API for managing university makeup class schedules, "
        "classroom availability, and clash-free bookings."
    )
    APP_VERSION: str = "0.1.0"
    APP_ENV: str = "development"
    DEBUG: bool = True

    # Reserved prefix for domain API routers in upcoming phases
    API_V1_PREFIX: str = "/api/v1"

    # React frontend origins allowed during local development (Vite & CRA)
    CORS_ORIGINS: Annotated[List[str], NoDecode] = [
        "http://localhost:3000",
        "http://127.0.0.1:3000",
        "http://localhost:5173",
        "http://127.0.0.1:5173",
    ]

    # Database configuration (environment-driven, SQLite by default)
    DATABASE_URL: str = "sqlite:///./makeup_finder.db"
    DATABASE_ECHO: bool = False
    AUTO_CREATE_TABLES: bool = True

    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        case_sensitive=True,
        extra="ignore",
    )

    @field_validator("CORS_ORIGINS", mode="before")
    @classmethod
    def parse_cors_origins(cls, value: object) -> List[str]:
        """Allow comma-separated origins or a JSON array in .env."""
        if isinstance(value, str):
            stripped = value.strip()
            if stripped.startswith("["):
                parsed = json.loads(stripped)
                if isinstance(parsed, list):
                    return [str(origin).strip() for origin in parsed if str(origin).strip()]
            return [origin.strip() for origin in stripped.split(",") if origin.strip()]
        if isinstance(value, list):
            return [str(origin).strip() for origin in value if str(origin).strip()]
        raise ValueError("CORS_ORIGINS must be a list of URLs or a comma-separated string.")


@lru_cache
def get_settings() -> Settings:
    """Return a cached Settings instance."""
    return Settings()
