import pytest
from httpx import ASGITransport, AsyncClient
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.database import get_session
from app.main import app
from app.models.user import User


@pytest.mark.asyncio
async def test_profiles_include_follows(db_session: AsyncSession) -> None:
    """проверка подписчиков и подписки в профилях юзеров"""
    alice = User(name="Alice", api_key="alica-profile-key")
    john = User(name="John", api_key="john-profile-key")

    db_session.add_all([alice, john])
    await db_session.flush()

    async def override_session():
        yield db_session

    app.dependency_overrides[get_session] = override_session

    try:
        transport = ASGITransport(app=app)

        async with AsyncClient(
            transport=transport,
            base_url="http://test",
            headers={"api-key": alice.api_key},
        ) as client:
            response = await client.post(f"/api/users/{john.id}/follow")
            assert response.status_code == 200

            response = await client.get("/api/users/me")
            assert response.status_code == 200

            my_profile = response.json()["user"]
            assert my_profile["following"] == [{"id": john.id, "name": "John"}]
            assert my_profile["followers"] == []

            response = await client.get(f"/api/users/{john.id}")
            assert response.status_code == 200

            john_profile = response.json()["user"]
            print("Requested user:", john.id)
            print("Returned profile:", john_profile)
            assert john_profile["followers"] == [{"id": alice.id, "name": "Alice"}]
            assert john_profile["following"] == []

    finally:
        app.dependency_overrides.clear()
