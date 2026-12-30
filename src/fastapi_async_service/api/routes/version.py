from importlib.metadata import version
from typing import Literal

from fastapi import APIRouter
from pydantic import BaseModel

router = APIRouter(prefix="/version", tags=["version"])


class VersionResponse(BaseModel):
    version: str
    status: Literal["ok"] = "ok"


@router.get("")
async def get_version() -> VersionResponse:
    return VersionResponse(version=version("fastapi-async-service"))
