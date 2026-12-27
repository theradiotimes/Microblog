import pytest
from httpx import ASGITransport, AsyncClient
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.database import get_session
from app.main import app
from app.models.follow import Follow
from app.models.user import User


@pytest.mark.asyncio
async def test_follow_and_unfollow(db_session: AsyncSession) -> None:
    """проверка создания, повторения и удаления подписки"""
    alice = User(name="Sample", api_key="sample-follow-key")
    bob = User(name="Bob", api_key="bob-follow-key")

    db_session.add_all([alice, bob])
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
            url = f"/api/users/{bob.id}/follow"

            response = await client.post(url)
            assert response.status_code == 200
            assert response.json() == {"result": True}

            response = await client.post(url)
            assert response.status_code == 200

            statement = select(Follow).where(
                Follow.follower_id == alice.id,
                Follow.following_id == bob.id,
            )
            follows = (await db_session.scalars(statement)).all()
            assert len(follows) == 1

            response = await client.delete(url)
            assert response.status_code == 200
            assert response.json() == {"result": True}

            follows = (await db_session.scalars(statement)).all()
            assert len(follows) == 0

    finally:
        app.dependency_overrides.clear()


@pytest.mark.asyncio
async def test_follow_invalid_target(db_session: AsyncSession) -> None:
    """запрет подписки на себя и не существующего юзера"""
    alice = User(name="Sample", api_key="sample-invalid-follow-key")

    db_session.add(alice)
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
            response = await client.post(f"/api/users/{alice.id}/follow")
            assert response.status_code == 400

            response = await client.post("/api/users/999999999/follow")
            assert response.status_code == 404

    finally:
        app.dependency_overrides.clear()
