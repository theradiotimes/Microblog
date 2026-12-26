from typing import Annotated

from fastapi import APIRouter, Depends

from app.api.dependencies import get_current_user
from app.models.user import User
from app.schemas.user import UserProfile, UserProfileResponse

router = APIRouter(prefix="/api/users", tags=["Users"])


@router.get(
    "/me", response_model=UserProfileResponse, summary="получить собственный профиль"
)
async def get_my_profile(
    current_user: Annotated[User, Depends(get_current_user)],
) -> UserProfileResponse:
    """возврат профиля авторизованного юзера"""
    profile = UserProfile.model_validate(current_user)
    return UserProfileResponse(user=profile)
