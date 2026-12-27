from fastapi import HTTPException, status
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.media import Media
from app.models.tweet import Tweet


async def create_tweet(
    session: AsyncSession,
    author_id: int,
    content: str,
    media_ids: list[int] | None = None,
) -> int:
    """создание публикации и возврат ее идентификатора"""
    content = content.strip()

    if not content:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST, detail="Tweet cannot be empty"
        )

    media_ids = media_ids or []
    media_files: list[Media] = []

    if media_ids:
        statement = select(Media).where(
            Media.id.in_(media_ids),
            Media.uploader_id == author_id,
            Media.tweet_id.is_(None),
        )

        media_files = list((await session.scalars(statement)).all())

        if len(media_files) != len(media_ids):
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST, detail="Invalid media ID"
            )

    tweet = Tweet(author_id=author_id, content=content)
    session.add(tweet)
    await session.flush()

    for media in media_files:
        media.tweet_id = tweet.id

    tweet_id: int = tweet.id
    await session.commit()
    return tweet_id


async def delete_tweet(
    session: AsyncSession, tweet_id: int, current_user_id: int
) -> None:
    """удаление поста при условии принадлежности юзеру"""
    tweet = await session.get(Tweet, tweet_id)
    if tweet is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND, detail="Tweet not found"
        )

    if tweet.author_id != current_user_id:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Cannot delete another users tweet",
        )

    await session.delete(tweet)
    await session.commit()
