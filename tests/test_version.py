from httpx import ASGITransport, AsyncClient

from fastapi_async_service.main import create_app


async def test_version() -> None:
    transport = ASGITransport(app=create_app())
    async with AsyncClient(transport=transport, base_url="http://test") as client:
        response = await client.get("/version")

    assert response.status_code == 200
    assert response.json() == {"version": "0.1.0", "status": "ok"}
