from __future__ import annotations

import logging
from time import monotonic
from typing import Any

from fastapi import APIRouter, Depends, Request, Response, status
from sqlalchemy import text
from sqlalchemy.exc import SQLAlchemyError
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.config import Settings
from app.dependencies import get_app_settings, get_session

router = APIRouter(tags=["health"])
logger = logging.getLogger(__name__)


@router.get("/health")
async def health_check(
    request: Request,
    response: Response,
    settings: Settings = Depends(get_app_settings),
    session: AsyncSession = Depends(get_session),
) -> dict[str, Any]:
    database_status = "ok"

    try:
        await session.execute(text("SELECT 1"))
    except SQLAlchemyError:
        database_status = "unreachable"
        response.status_code = status.HTTP_503_SERVICE_UNAVAILABLE
        logger.warning(
            "database health check failed",
            exc_info=True,
            extra={
                "request_id": getattr(request.state, "request_id", None),
                "method": request.method,
                "path": request.url.path,
                "status_code": status.HTTP_503_SERVICE_UNAVAILABLE,
            },
        )

    started_at = getattr(request.app.state, "started_at_monotonic", None)
    uptime_seconds = (
        round(monotonic() - started_at, 3)
        if started_at is not None
        else 0.0
    )

    return {
        "application": settings.application.app_name,
        "version": settings.application.version,
        "environment": settings.application.app_env,
        "database": {"status": database_status},
        "uptime": uptime_seconds,
    }
