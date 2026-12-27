from pydantic import BaseModel


class ErrorResponse(BaseModel):
    """ответ API при ошибке"""

    result: bool = False
    error_type: str
    error_message: str
