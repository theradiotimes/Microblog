from typing import Annotated

from fastapi import APIRouter, Depends
from sqlalchemy.ext.asyncio import AsyncSession

from app.api.dependencies import get_current_user
from app.api.responses import ERROR_RESPONSES
from app.core.database import get_session
from app.models.user import User
from app.schemas.user import OperationResponse, UserProfileResponse
from app.services.follows import follow_user, unfollow_user
from app.services.profiles import get_user_profile

router = APIRouter(
    prefix="/api/users",
    tags=["Users"],
    responses={401: ERROR_RESPONSES[401]},
)


@router.get(
    "/me", response_model=UserProfileResponse, summary="получить собственный профиль"
)
async def get_my_profile(
    current_user: Annotated[User, Depends(get_current_user)],
    session: Annotated[AsyncSession, Depends(get_session)],
) -> UserProfileResponse:
    """возврат профиля авторизованного юзера"""
    profile = await get_user_profile(session=session, user_id=current_user.id)

    return UserProfileResponse(user=profile)


@router.post(
    "/{user_id}/follow",
    response_model=OperationResponse,
    summary="подписаться на пользователя",
    responses={
        400: ERROR_RESPONSES[400],
        404: ERROR_RESPONSES[404],
        422: ERROR_RESPONSES[422],
    },
)
async def follow(
    user_id: int,
    current_user: Annotated[User, Depends(get_current_user)],
    session: Annotated[AsyncSession, Depends(get_session)],
) -> OperationResponse:
    """создание подписки на указаноого юзера"""
    await follow_user(
        session=session, follower_id=current_user.id, following_id=user_id
    )
    return OperationResponse()


@router.delete(
    "/{user_id}/follow",
    response_model=OperationResponse,
    summary="отписаться от пользователя",
    responses={
        422: ERROR_RESPONSES[422],
    },
)
async def unfollow(
    user_id: int,
    current_user: Annotated[User, Depends(get_current_user)],
    session: Annotated[AsyncSession, Depends(get_session)],
) -> OperationResponse:
    """удаление подписки на указаноого юзера"""
    await unfollow_user(
        session=session, follower_id=current_user.id, following_id=user_id
    )
    return OperationResponse()


@router.get(
    "/{user_id}",
    response_model=UserProfileResponse,
    summary="получение профиля пользователя",
    responses={
        404: ERROR_RESPONSES[404],
        422: ERROR_RESPONSES[422],
    },
    dependencies=[Depends(get_current_user)],
)
async def get_profile(
    user_id: int,
    session: Annotated[AsyncSession, Depends(get_session)],
) -> UserProfileResponse:
    """получение профиля юзера по идентификатору"""
    profile = await get_user_profile(session=session, user_id=user_id)
    return UserProfileResponse(user=profile)
