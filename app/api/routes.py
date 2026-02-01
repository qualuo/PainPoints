"""API route definitions."""

from __future__ import annotations

import logging

from fastapi import APIRouter, HTTPException, status

from app.api.schemas import (
    CreateResponse,
    ErrorResponse,
    HealthResponse,
    InsightsResponse,
    PainPointCreate,
    PainPointListResponse,
)
from app.db.repository import PainPoint, get_repository

logger = logging.getLogger(__name__)

router = APIRouter()


@router.get("/health", response_model=HealthResponse)
async def health_check():
    """Readiness check endpoint."""
    return {"status": "ok"}


@router.post(
    "/painpoints",
    response_model=CreateResponse,
    status_code=status.HTTP_201_CREATED,
    responses={400: {"model": ErrorResponse}},
)
async def create_painpoint(payload: PainPointCreate):
    """Create a new pain point entry."""
    repo = await get_repository()

    painpoint = PainPoint(
        name=payload.name or "",
        email=payload.email or "",
        role=payload.role or "",
        area=payload.area or "general",
        severity=payload.severity,
        description=payload.description.strip(),
    )

    new_id = await repo.create(painpoint)

    logger.info(
        "Pain point created",
        extra={
            "painpoint_id": new_id,
            "area": painpoint.area,
            "severity": painpoint.severity,
        },
    )

    return {"id": new_id, "message": "Pain point captured."}


@router.get("/painpoints", response_model=PainPointListResponse)
async def list_painpoints():
    """List the latest 200 pain point entries."""
    repo = await get_repository()
    items = await repo.list_recent(200)

    return {
        "items": [item.to_dict() for item in items],
        "count": len(items),
    }


@router.get("/insights", response_model=InsightsResponse)
async def get_insights():
    """Get aggregated insights from all pain points."""
    repo = await get_repository()
    return await repo.get_insights()
