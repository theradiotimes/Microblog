from typing import Annotated

from fastapi import Depends, HTTPException, Security, status
from fastapi.security import APIKeyHeader
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.database import get_session
from app.models.user import User

api_key_header = APIKeyHeader(name="api-key", auto_error=False)


async def get_current_user(
    session: Annotated[AsyncSession, Depends(get_session)],
    api_key: Annotated[str | None, Security(api_key_header)],
) -> User:
    """поиск юзера по api-ключу из заголовка запроса"""
    if not api_key:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED, detail="API key required"
        )

    result = await session.execute(select(User).where(User.api_key == api_key))
    user = result.scalar_one_or_none()

    if user is None:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED, detail="invalid API key"
        )

    return user
