from pathlib import Path

import pytest
from fastapi.routing import Mount
from fastapi.staticfiles import StaticFiles
from httpx import ASGITransport, AsyncClient
from sqlalchemy.ext.asyncio import AsyncSession

import app.services.media as media_service
from app.core.database import get_session
from app.main import app
from app.models.follow import Follow
from app.models.media import Media
from app.models.user import User


@pytest.mark.asyncio
async def test_upload_media(
    db_session: AsyncSession,
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    """проверка загрузки меда и создания записи в БД"""
    monkeypatch.setattr(media_service, "UPLOAD_DIR", tmp_path)

    static_app = next(
        route.app
        for route in app.routes
        if isinstance(route, Mount) and route.path == "/uploads"
    )

    assert isinstance(static_app, StaticFiles)
    monkeypatch.setattr(static_app, "directory", str(tmp_path))
    monkeypatch.setattr(static_app, "all_directories", [str(tmp_path)])

    user = User(name="Alice", api_key="alice-media-key")
    db_session.add(user)
    await db_session.flush()

    async def override_session():
        yield db_session

    app.dependency_overrides[get_session] = override_session

    try:
        transport = ASGITransport(app=app)

        async with AsyncClient(
            transport=transport,
            base_url="http://test",
            headers={"api-key": user.api_key},
        ) as client:
            response = await client.post(
                "/api/medias",
                files={"file": ("image.png", b"test-image", "image/png")},
            )

        assert response.status_code == 200
        assert response.json()["result"] is True

        media_id = response.json()["media_id"]
        media = await db_session.get(Media, media_id)

        assert media is not None
        assert media.uploader_id == user.id
        assert media.tweet_id is None

        saved_file = tmp_path / Path(media.file_path).name
        assert saved_file.exists()
        assert saved_file.read_bytes() == b"test-image"

        async with AsyncClient(
            transport=ASGITransport(app=app),
            base_url="http://test",
            headers={"api-key": user.api_key},
        ) as client:
            response = await client.post(
                "/api/tweets",
                json={
                    "tweet_data": "Tweet with image",
                    "tweet_media_ids": [media_id],
                },
            )

        assert response.status_code == 201
        assert response.json()["result"] is True

        tweet_id = response.json()["tweet_id"]

        await db_session.refresh(media)
        assert media.tweet_id == tweet_id

        viewer = User(name="John", api_key="john-media-feed-key")
        db_session.add(viewer)
        await db_session.flush()

        db_session.add(
            Follow(
                follower_id=viewer.id,
                following_id=user.id,
            )
        )
        await db_session.flush()

        async with AsyncClient(
            transport=ASGITransport(app=app),
            base_url="http://test",
        ) as client:
            response = await client.get(media.file_path)

        assert response.status_code == 200
        assert response.content == b"test-image"

        async with AsyncClient(
            transport=ASGITransport(app=app),
            base_url="http://test",
            headers={"api-key": viewer.api_key},
        ) as client:
            response = await client.get("/api/tweets")

        assert response.status_code == 200

        tweets = response.json()["tweets"]
        assert len(tweets) == 1
        assert tweets[0]["id"] == tweet_id
        assert tweets[0]["attachments"] == [media.file_path]

    finally:
        app.dependency_overrides.clear()
