from typing import Annotated

from fastapi import APIRouter, Depends, status
from sqlalchemy.ext.asyncio import AsyncSession

from app.api.dependencies import get_current_user
from app.api.responses import ERROR_RESPONSES
from app.core.database import get_session
from app.models.user import User
from app.schemas.tweet import (
    TweetCreate,
    TweetCreateResponse,
    TweetDeleteResponse,
    TweetFeedResponse,
    TweetLikeResponse,
)
from app.services.feed import get_feed
from app.services.likes import like_tweet, unlike_tweet
from app.services.tweets import create_tweet, delete_tweet

router = APIRouter(
    prefix="/api/tweets", tags=["Tweets"], responses={401: ERROR_RESPONSES[401]}
)


@router.post(
    "",
    response_model=TweetCreateResponse,
    status_code=status.HTTP_201_CREATED,
    summary="создать пост",
    responses={
        400: ERROR_RESPONSES[400],
        422: ERROR_RESPONSES[422],
    },
)
async def publish_tweet(
    data: TweetCreate,
    current_user: Annotated[User, Depends(get_current_user)],
    session: Annotated[AsyncSession, Depends(get_session)],
) -> TweetCreateResponse:
    """создаине поста от имени авторизованного юзера"""
    tweet_id = await create_tweet(
        session=session,
        author_id=current_user.id,
        content=data.tweet_data,
        media_ids=data.tweet_media_ids,
    )
    return TweetCreateResponse(tweet_id=tweet_id)


@router.delete(
    "/{tweet_id}",
    response_model=TweetDeleteResponse,
    summary="удалить пост",
    responses={
        403: ERROR_RESPONSES[403],
        404: ERROR_RESPONSES[404],
        422: ERROR_RESPONSES[422],
    },
)
async def remove_tweet(
    tweet_id: int,
    current_user: Annotated[User, Depends(get_current_user)],
    session: Annotated[AsyncSession, Depends(get_session)],
) -> TweetDeleteResponse:
    """удаление собственного поста"""
    await delete_tweet(
        session=session, tweet_id=tweet_id, current_user_id=current_user.id
    )
    return TweetDeleteResponse()


@router.post(
    "/{tweet_id}/likes",
    response_model=TweetLikeResponse,
    summary="лайк на пост",
    responses={
        404: ERROR_RESPONSES[404],
        422: ERROR_RESPONSES[422],
    },
)
async def add_like(
    tweet_id: int,
    current_user: Annotated[User, Depends(get_current_user)],
    session: Annotated[AsyncSession, Depends(get_session)],
) -> TweetLikeResponse:
    """установка лайка от имени юзера"""
    await like_tweet(session=session, tweet_id=tweet_id, user_id=current_user.id)
    return TweetLikeResponse()


@router.delete(
    "/{tweet_id}/likes",
    response_model=TweetLikeResponse,
    summary="анлайк на пост",
    responses={
        422: ERROR_RESPONSES[422],
    },
)
async def remove_like(
    tweet_id: int,
    current_user: Annotated[User, Depends(get_current_user)],
    session: Annotated[AsyncSession, Depends(get_session)],
) -> TweetLikeResponse:
    """снять лайк с поста"""
    await unlike_tweet(session=session, tweet_id=tweet_id, user_id=current_user.id)
    return TweetLikeResponse()


@router.get(
    "",
    response_model=TweetFeedResponse,
    summary="получение ленты постов",
)
async def read_feed(
    current_user: Annotated[User, Depends(get_current_user)],
    session: Annotated[AsyncSession, Depends(get_session)],
) -> TweetFeedResponse:
    """посты из подписок текущего юзера"""
    tweets = await get_feed(session=session, user_id=current_user.id)
    return TweetFeedResponse(tweets=tweets)
