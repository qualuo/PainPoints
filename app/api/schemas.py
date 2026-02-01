"""Pydantic schemas for API request/response validation."""

from __future__ import annotations

import re
from typing import Any, Dict, List, Optional

from pydantic import BaseModel, Field, field_validator


class PainPointCreate(BaseModel):
    """Schema for creating a new pain point."""

    name: Optional[str] = ""
    email: Optional[str] = ""
    role: Optional[str] = ""
    area: Optional[str] = "general"
    severity: int = Field(default=3, ge=1, le=5)
    description: str = Field(..., min_length=10)

    @field_validator("email")
    @classmethod
    def validate_email(cls, v: Optional[str]) -> str:
        """Validate email format if provided."""
        if not v:
            return ""
        v = v.strip()
        if v and not re.match(r"^[^@\s]+@[^@\s]+\.[^@\s]+$", v):
            raise ValueError("Email format looks invalid.")
        return v

    @field_validator("name", "role")
    @classmethod
    def truncate_short_fields(cls, v: Optional[str]) -> str:
        """Truncate name and role to 120 chars."""
        if not v:
            return ""
        return v.strip()[:120]

    @field_validator("email", mode="after")
    @classmethod
    def truncate_email(cls, v: str) -> str:
        """Truncate email to 200 chars."""
        return v[:200] if v else ""

    @field_validator("area")
    @classmethod
    def normalize_area(cls, v: Optional[str]) -> str:
        """Normalize area field."""
        if not v:
            return "general"
        v = v.strip()[:80]
        return v if v else "general"


class PainPointResponse(BaseModel):
    """Schema for pain point in responses."""

    id: int
    name: str
    email: str
    role: str
    area: str
    severity: int
    description: str
    created_at: Optional[str] = None


class PainPointListResponse(BaseModel):
    """Schema for list of pain points response."""

    items: List[Dict[str, Any]]
    count: int


class CreateResponse(BaseModel):
    """Schema for create response."""

    id: int
    message: str


class AreaStat(BaseModel):
    """Schema for area statistics."""

    area: str
    count: int
    avg_severity: float


class KeywordStat(BaseModel):
    """Schema for keyword statistics."""

    keyword: str
    mentions: int


class InsightsResponse(BaseModel):
    """Schema for insights response."""

    by_area: List[Dict[str, Any]]
    top_keywords: List[Dict[str, Any]]
    total_reports: int


class HealthResponse(BaseModel):
    """Schema for health check response."""

    status: str


class ErrorResponse(BaseModel):
    """Schema for error responses."""

    error: str
