import pytest
from fastapi import HTTPException
from sqlalchemy.ext.asyncio import AsyncSession

from app.api.dependencies import get_current_user
from app.models.user import User


@pytest.mark.asyncio
async def test_auth_valid_key(db_session: AsyncSession) -> None:
    """уже существующий ключ возвращает юзера"""
    user = User(name="test user", api_key="valid-test-key")
    db_session.add(user)
    await db_session.flush()
    result = await get_current_user(session=db_session, api_key="valid-test-key")

    assert result.id == user.id
    assert result.name == "test user"


@pytest.mark.asyncio
async def test_auth_invalid_key(db_session: AsyncSession) -> None:
    """неизвестный api возвращает 401"""
    with pytest.raises(HTTPException) as http_exception:
        await get_current_user(session=db_session, api_key="invalid-test-key")

    assert http_exception.value.status_code == 401


@pytest.mark.asyncio
async def test_auth_missing_key(db_session: AsyncSession) -> None:
    """отсутствующий ключ возвращает 401"""
    with pytest.raises(HTTPException) as http_exception:
        await get_current_user(session=db_session, api_key=None)

    assert http_exception.value.status_code == 401
