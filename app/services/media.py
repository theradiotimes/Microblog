import asyncio
from pathlib import Path
from uuid import uuid4

from fastapi import UploadFile
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.media import Media

UPLOAD_DIR = Path("uploads")


async def save_media(session: AsyncSession, uploader_id: int, file: UploadFile) -> int:
    """сохранение загруженного файла и возврат идентификатора"""
    UPLOAD_DIR.mkdir(parents=True, exist_ok=True)
    extention = Path(file.filename or "").suffix.lower()
    filename = f"{uuid4().hex}{extention}"
    file_path = UPLOAD_DIR / filename

    try:
        content = await file.read()
        await asyncio.to_thread(file_path.write_bytes, content)

        media = Media(uploader_id=uploader_id, file_path=f"/uploads/{filename}")
        session.add(media)
        await session.flush()

        media_id: int = media.id
        await session.commit()

        return media_id
    except Exception:
        await session.rollback()

        file_path.unlink(missing_ok=True)
        raise

    finally:
        await file.close()
