from fastapi import HTTPException, status
from sqlalchemy import delete, select
from sqlalchemy.dialects.postgresql import insert
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.like import Like
from app.models.tweet import Tweet


async def like_tweet(session: AsyncSession, user_id: int, tweet_id: int) -> None:
    """лайк посту"""
    tweet_exists = await session.scalar(select(Tweet.id).where(Tweet.id == tweet_id))
    if tweet_exists is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND, detail="Tweet not found"
        )
    statement = (
        insert(Like).values(user_id=user_id, tweet_id=tweet_id).on_conflict_do_nothing()
    )
    await session.execute(statement)
    await session.commit()


async def unlike_tweet(session: AsyncSession, user_id: int, tweet_id: int) -> None:
    """снять лайк с поста"""
    statement = delete(Like).where(Like.user_id == user_id, Like.tweet_id == tweet_id)
    await session.execute(statement)
    await session.commit()
