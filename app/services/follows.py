from fastapi import HTTPException, status
from sqlalchemy import delete, select
from sqlalchemy.dialects.postgresql import insert
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.follow import Follow
from app.models.user import User


async def follow_user(
    session: AsyncSession, follower_id: int, following_id: int
) -> None:
    """подписка одного юзера на другого"""
    if follower_id == following_id:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST, detail="You cannot follow yourself"
        )
    target = await session.scalar(select(User.id).where(User.id == following_id))
    if target is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND, detail="User not found"
        )
    statement = (
        insert(Follow)
        .values(follower_id=follower_id, following_id=following_id)
        .on_conflict_do_nothing(constraint="uq_follows_follower_following")
    )

    await session.execute(statement)
    await session.commit()


async def unfollow_user(session: AsyncSession, follower_id: int, following_id) -> None:
    """отписка юзера от другого юзера"""
    statement = delete(Follow).where(
        Follow.follower_id == follower_id, Follow.following_id == following_id
    )
    await session.execute(statement)
    await session.commit()
