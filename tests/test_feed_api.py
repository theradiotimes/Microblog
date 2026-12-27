import pytest
from httpx import ASGITransport, AsyncClient
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.database import get_session
from app.main import app
from app.models.follow import Follow
from app.models.like import Like
from app.models.tweet import Tweet
from app.models.user import User


@pytest.mark.asyncio
async def test_feed_filters_and_sorts_tweets(
    db_session: AsyncSession,
) -> None:
    """проверка фильтрации и сортировки постов в ленте"""
    alice = User(name="Alice", api_key="alice-feed-key")
    john = User(name="John", api_key="john-feed-key")
    bob = User(name="Bob", api_key="bob-feed-key")

    db_session.add_all([alice, john, bob])
    await db_session.flush()

    db_session.add(Follow(follower_id=alice.id, following_id=john.id))

    popular = Tweet(author_id=john.id, content="Most popular tweet")
    ordinary = Tweet(author_id=john.id, content="Basic tweet")
    hidden = Tweet(author_id=bob.id, content="Hidden tweet")

    db_session.add_all([popular, ordinary, hidden])
    await db_session.flush()

    db_session.add_all(
        [
            Like(user_id=alice.id, tweet_id=popular.id),
            Like(user_id=bob.id, tweet_id=popular.id),
        ]
    )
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
            response = await client.get("/api/tweets")

            assert response.status_code == 200
            assert response.json()["result"] is True

            tweets = response.json()["tweets"]

            assert [tweet["id"] for tweet in tweets] == [
                popular.id,
                ordinary.id,
            ]

            assert tweets[0]["author"] == {
                "id": john.id,
                "name": "John",
            }

            assert len(tweets[0]["likes"]) == 2
            assert tweets[1]["likes"] == []

    finally:
        app.dependency_overrides.clear()
