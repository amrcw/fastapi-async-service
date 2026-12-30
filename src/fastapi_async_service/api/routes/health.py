import asyncio
import logging
from typing import Literal

from fastapi import APIRouter, HTTPException, status
from pydantic import BaseModel
from sqlalchemy import text

from fastapi_async_service.api.deps import SessionDep

logger = logging.getLogger(__name__)

router = APIRouter(prefix="/health", tags=["health"])

READINESS_TIMEOUT_SECONDS = 5


class HealthResponse(BaseModel):
    status: Literal["ok"] = "ok"


@router.get("")
async def liveness() -> HealthResponse:
    """The process is up. Deliberately does not touch the database."""
    return HealthResponse()


@router.get("/ready")
async def readiness(session: SessionDep) -> HealthResponse:
    """The service can reach the database."""
    try:
        async with asyncio.timeout(READINESS_TIMEOUT_SECONDS):
            await session.execute(text("SELECT 1"))
    except Exception as exc:  # driver, network and timeout errors all mean "not ready"
        logger.warning("Readiness check failed", exc_info=True)
        raise HTTPException(
            status.HTTP_503_SERVICE_UNAVAILABLE, detail="database unavailable"
        ) from exc
    return HealthResponse()
