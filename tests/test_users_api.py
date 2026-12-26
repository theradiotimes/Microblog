from collections.abc import AsyncGenerator

import pytest
from httpx import ASGITransport, AsyncClient
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.database import get_session
from app.main import app
from app.models.user import User


@pytest.fixture
async def client(db_session: AsyncSession) -> AsyncGenerator[AsyncClient, None]:
    """изолированный тестовый http клиент"""

    async def override_get_session() -> AsyncGenerator[AsyncSession, None]:
        yield db_session

    app.dependency_overrides[get_session] = override_get_session
    try:
        transport = ASGITransport(app=app)

        async with AsyncClient(
            transport=transport, base_url="http://test"
        ) as http_client:
            yield http_client
    finally:
        app.dependency_overrides.clear()


@pytest.mark.asyncio
async def test_get_my_profile_success(
    client: AsyncClient, db_session: AsyncSession
) -> None:
    """имеющийся api-ключ открывает профиль юзера"""
    user = User(name="sample", api_key="sample-test-key")
    db_session.add(user)
    await db_session.flush()

    response = await client.get(
        "/api/users/me",
        headers={"api-key": "sample-test-key"},
    )
    assert response.status_code == 200
    assert response.json() == {
        "result": True,
        "user": {"id": user.id, "name": "sample", "followers": [], "following": []},
    }


@pytest.mark.asyncio
async def test_get_my_profile_without_key(client: AsyncClient) -> None:
    """отсутствующий api-ключ возвращает 401"""
    response = await client.get("/api/users/me")
    assert response.status_code == 401


@pytest.mark.asyncio
async def test_get_my_profile_invalid_key(client: AsyncClient) -> None:
    """неизвестный api-ключ возвращает 401"""
    response = await client.get("/api/users/me", headers={"api-key": "unknown-key"})
    assert response.status_code == 401
