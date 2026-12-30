from httpx import ASGITransport, AsyncClient
from sqlalchemy import text
from sqlalchemy.ext.asyncio import AsyncSession

from fastapi_async_service.core.config import Settings
from fastapi_async_service.main import create_app


async def test_liveness(client: AsyncClient) -> None:
    response = await client.get("/health")

    assert response.status_code == 200
    assert response.json() == {"status": "ok"}


async def test_readiness(client: AsyncClient) -> None:
    response = await client.get("/health/ready")

    assert response.status_code == 200
    assert response.json() == {"status": "ok"}


async def test_readiness_when_database_is_unreachable() -> None:
    settings = Settings.model_validate(
        {"database_url": "postgresql+asyncpg://user:pass@127.0.0.1:1/db"}
    )
    app = create_app(settings)

    async with (
        app.router.lifespan_context(app),
        AsyncClient(transport=ASGITransport(app=app), base_url="http://test") as client,
    ):
        response = await client.get("/health/ready")

    assert response.status_code == 503


async def test_db_session_survives_commit(db_session: AsyncSession) -> None:
    await db_session.execute(text("CREATE TABLE scratch (id int)"))
    await db_session.commit()

    assert await db_session.scalar(text("SELECT count(*) FROM scratch")) == 0


async def test_db_session_commit_was_rolled_back(db_session: AsyncSession) -> None:
    assert await db_session.scalar(text("SELECT to_regclass('scratch')")) is None
