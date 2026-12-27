import pytest
from httpx import ASGITransport, AsyncClient
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.database import get_session
from app.main import app
from app.models.like import Like
from app.models.tweet import Tweet
from app.models.user import User


@pytest.mark.asyncio
async def test_create_tweet(db_session: AsyncSession) -> None:
    """проверка создания поста авторизованным юзером"""
    author = User(name="John", api_key="john-tweet-key")

    db_session.add(author)
    await db_session.flush()

    async def override_session():
        yield db_session

    app.dependency_overrides[get_session] = override_session

    try:
        transport = ASGITransport(app=app)

        async with AsyncClient(
            transport=transport,
            base_url="http://test",
            headers={"api-key": author.api_key},
        ) as client:
            response = await client.post(
                "/api/tweets",
                json={"tweet_data": "Hello, Microblog!"},
            )

            assert response.status_code == 201
            assert response.json()["result"] is True

            tweet_id = response.json()["tweet_id"]
            tweet = await db_session.get(Tweet, tweet_id)

            assert tweet is not None
            assert tweet.author_id == author.id
            assert tweet.content == "Hello, Microblog!"

    finally:
        app.dependency_overrides.clear()


@pytest.mark.asyncio
async def test_create_blank_tweet(db_session: AsyncSession) -> None:
    """запрет создания пустого поста (например, из пробелов)"""
    author = User(name="John", api_key="john-blank-tweet-key")
    db_session.add(author)
    await db_session.flush()

    async def override_session():
        yield db_session

    app.dependency_overrides[get_session] = override_session

    try:
        transport = ASGITransport(app=app)
        async with AsyncClient(
            transport=transport,
            base_url="http://test",
            headers={"api-key": author.api_key},
        ) as client:
            response = await client.post("/api/tweets", json={"tweet_data": "     "})
            assert response.status_code == 400
            assert response.json() == {
                "result": False,
                "error_type": "HTTPException",
                "error_message": "Tweet cannot be empty",
            }
    finally:
        app.dependency_overrides.clear()


@pytest.mark.asyncio
async def test_delete_tweet_permissions(db_session: AsyncSession) -> None:
    """проверка запрета удаления чужого поста и доступа к удалению своего"""
    alice = User(name="Alice", api_key="alice-delete-key")
    john = User(name="John", api_key="john-delete-key")

    db_session.add_all([alice, john])
    await db_session.flush()

    tweet = Tweet(author_id=alice.id, content="My first tweet")
    db_session.add(tweet)
    await db_session.flush()

    async def override_session():
        yield db_session

    app.dependency_overrides[get_session] = override_session

    try:
        transport = ASGITransport(app=app)
        url = f"/api/tweets/{tweet.id}"

        async with AsyncClient(
            transport=transport,
            base_url="http://test",
        ) as client:
            response = await client.delete(
                url,
                headers={"api-key": john.api_key},
            )
            assert response.status_code == 403

            assert await db_session.get(Tweet, tweet.id) is not None

            response = await client.delete(
                url,
                headers={"api-key": alice.api_key},
            )
            assert response.status_code == 200
            assert response.json() == {"result": True}

            db_session.expire_all()
            assert await db_session.get(Tweet, tweet.id) is None

    finally:
        app.dependency_overrides.clear()


@pytest.mark.asyncio
async def test_like_and_unlike_tweet(db_session: AsyncSession) -> None:
    """проверка постановки и удаления лайка"""
    alice = User(name="Alice", api_key="alice-like-key")
    john = User(name="John", api_key="john-like-key")

    db_session.add_all([alice, john])
    await db_session.flush()

    tweet = Tweet(author_id=alice.id, content="Hello, microblog!")
    db_session.add(tweet)
    await db_session.flush()

    async def override_session():
        yield db_session

    app.dependency_overrides[get_session] = override_session

    try:
        transport = ASGITransport(app=app)
        url = f"/api/tweets/{tweet.id}/likes"

        async with AsyncClient(
            transport=transport,
            base_url="http://test",
            headers={"api-key": john.api_key},
        ) as client:
            response = await client.post(url)
            assert response.status_code == 200
            assert response.json() == {"result": True}

            response = await client.post(url)
            assert response.status_code == 200

            statement = select(Like).where(
                Like.user_id == john.id,
                Like.tweet_id == tweet.id,
            )
            likes = (await db_session.scalars(statement)).all()
            assert len(likes) == 1

            response = await client.delete(url)
            assert response.status_code == 200
            assert response.json() == {"result": True}

            db_session.expire_all()
            likes = (await db_session.scalars(statement)).all()
            assert len(likes) == 0

    finally:
        app.dependency_overrides.clear()
