from collections.abc import AsyncGenerator

import pytest
from sqlalchemy.engine import make_url
from sqlalchemy.ext.asyncio import AsyncSession, create_async_engine

from app.core.config import settings
from app.models import User


@pytest.fixture
async def db_session() -> AsyncGenerator[AsyncSession, None]:
    """сессия с откатом изменений"""
    database_url = make_url(settings.database_url).set(database="microblog_test")

    if database_url.database != "microblog_test":
        raise RuntimeError("Tests must use microblog_test database")

    engine = create_async_engine(database_url)

    try:
        async with engine.begin() as connection:
            await connection.run_sync(User.metadata.create_all)

        async with engine.connect() as connection:
            transaction = await connection.begin()

            try:
                async with AsyncSession(
                    bind=connection,
                    expire_on_commit=False,
                ) as session:
                    yield session
            finally:
                await transaction.rollback()
    finally:
        await engine.dispose()
