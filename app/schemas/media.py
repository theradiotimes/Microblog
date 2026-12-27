from pydantic import BaseModel


class MediaUploadResponse(BaseModel):
    """ответ после загрузки медиа"""

    result: bool = True
    media_id: int
