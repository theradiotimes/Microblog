from fastapi import HTTPException, status
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.follow import Follow
from app.models.user import User
from app.schemas.user import UserProfile, UserShort


async def get_user_profile(session: AsyncSession, user_id: int) -> UserProfile:
    """получение профиля юзера с его подписками"""
    user = await session.get(User, user_id)
    if user is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND, detail="User not found"
        )

    followers_query = (
        select(User)
        .join(Follow, Follow.follower_id == User.id)
        .where(Follow.following_id == user.id)
        .order_by(User.id)
    )
    following_query = (
        select(User)
        .join(Follow, Follow.following_id == User.id)
        .where(Follow.follower_id == user_id)
        .order_by(User.id)
    )
    followers = (await session.scalars(followers_query)).all()
    following = (await session.scalars(following_query)).all()

    return UserProfile(
        id=user.id,
        name=user.name,
        followers=[UserShort.model_validate(item) for item in followers],
        following=[UserShort.model_validate(item) for item in following],
    )
