from typing import Annotated

from fastapi import APIRouter, Depends, File, UploadFile
from sqlalchemy.ext.asyncio import AsyncSession

from app.api.dependencies import get_current_user
from app.api.responses import ERROR_RESPONSES
from app.core.database import get_session
from app.models.user import User
from app.schemas.media import MediaUploadResponse
from app.services.media import save_media

router = APIRouter(
    prefix="/api/medias", tags=["Media"], responses={401: ERROR_RESPONSES[401]}
)


@router.post(
    "",
    response_model=MediaUploadResponse,
    summary="загрузка медиа",
    responses={
        422: ERROR_RESPONSES[422],
    },
)
async def upload_media(
    file: Annotated[UploadFile, File()],
    current_user: Annotated[User, Depends(get_current_user)],
    session: Annotated[AsyncSession, Depends(get_session)],
) -> MediaUploadResponse:
    """загрузка медиа и сохранение информации"""
    media_id = await save_media(session=session, uploader_id=current_user.id, file=file)
    return MediaUploadResponse(media_id=media_id)
