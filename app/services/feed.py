from collections import defaultdict

from sqlalchemy import func, select
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.follow import Follow
from app.models.like import Like
from app.models.media import Media
from app.models.tweet import Tweet
from app.models.user import User
from app.schemas.tweet import TweetAuthor, TweetFeedItem, TweetLike


async def get_feed(session: AsyncSession, user_id: int) -> list[TweetFeedItem]:
    """получение ленты постов по популярности"""
    statement = (
        select(Tweet)
        .join(Follow, Follow.following_id == Tweet.author_id)
        .outerjoin(Like, Like.tweet_id == Tweet.id)
        .where(Follow.follower_id == user_id)
        .group_by(Tweet.id)
        .order_by(func.count(Like.id).desc(), Tweet.created_at.desc(), Tweet.id.desc())
    )

    tweets = list((await session.scalars(statement)).all())
    if not tweets:
        return []

    tweet_ids = [tweet.id for tweet in tweets]
    author_ids = {tweet.author_id for tweet in tweets}

    # авторы постов
    authors_query = select(User).where(User.id.in_(author_ids))
    users = (await session.scalars(authors_query)).all()

    authors = {user.id: TweetAuthor(id=user.id, name=user.name) for user in users}

    # юзеры поставившие лайки
    likes_query = (
        select(Like.tweet_id, User.id, User.name)
        .join(User, User.id == Like.user_id)
        .where(Like.tweet_id.in_(tweet_ids))
        .order_by(Like.id)
    )

    likes: dict[int, list[TweetLike]] = defaultdict(list)

    for tweet_id, liker_id, liker_name in await session.execute(likes_query):
        likes[tweet_id].append(TweetLike(user_id=liker_id, name=liker_name))

    # привязанные медиа
    media_query = (
        select(Media.tweet_id, Media.file_path)
        .where(Media.tweet_id.in_(tweet_ids))
        .order_by(Media.id)
    )

    attachments: dict[int, list[str]] = defaultdict(list)

    for media_tweet_id, file_path in await session.execute(media_query):
        if media_tweet_id is not None:
            attachments[media_tweet_id].append(file_path)

    return [
        TweetFeedItem(
            id=tweet.id,
            content=tweet.content,
            author=authors[tweet.author_id],
            likes=likes.get(tweet.id, []),
            attachments=attachments.get(tweet.id, []),
        )
        for tweet in tweets
    ]
