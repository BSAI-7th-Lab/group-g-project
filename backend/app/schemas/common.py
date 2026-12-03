"""Shared Pydantic schemas for system endpoints and standardized errors."""

from datetime import datetime
from typing import Any, Optional

from pydantic import BaseModel, Field


class RootResponse(BaseModel):
    """Response schema for the root endpoint (GET /)."""

    message: str = Field(..., description="Welcome message for the API.")
    service: str = Field(..., description="Name of the backend service.")
    version: str = Field(..., description="Current API version.")
    environment: str = Field(..., description="Active runtime environment.")
    docs_url: str = Field(..., description="Interactive Swagger documentation path.")
    health_url: str = Field(..., description="Health check endpoint path.")


class HealthResponse(BaseModel):
    """Response schema for the health-check endpoint (GET /health)."""

    status: str = Field(..., description="Overall application health status.")
    service: str = Field(..., description="Name of the backend service.")
    version: str = Field(..., description="Current API version.")
    environment: str = Field(..., description="Active runtime environment.")
    database: str = Field(
        ...,
        description="Database readiness state (SQLite configured for later phases).",
    )
    timestamp: datetime = Field(..., description="Current UTC timestamp.")


class ErrorDetail(BaseModel):
    """Structured error payload included in all failed API responses."""

    code: str = Field(..., description="Machine-readable error identifier.")
    message: str = Field(..., description="Human-readable error explanation.")
    details: Optional[Any] = Field(
        default=None,
        description="Optional validation or contextual error details.",
    )


class ErrorResponse(BaseModel):
    """Standardized error envelope returned by exception handlers."""

    success: bool = Field(default=False)
    error: ErrorDetail
