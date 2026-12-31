from collections.abc import AsyncIterator
from contextlib import asynccontextmanager

from fastapi import FastAPI

from fastapi_async_service.api.routes import health, version
from fastapi_async_service.core.config import Settings, get_settings
from fastapi_async_service.db.session import create_engine, create_sessionmaker


def create_app(settings: Settings | None = None) -> FastAPI:
    @asynccontextmanager
    async def lifespan(app: FastAPI) -> AsyncIterator[None]:
        engine = create_engine(settings or get_settings())
        app.state.sessionmaker = create_sessionmaker(engine)
        try:
            yield
        finally:
            await engine.dispose()

    app = FastAPI(title="fastapi-async-service", lifespan=lifespan)
    app.include_router(health.router)
    app.include_router(version.router)
    return app


app = create_app()
