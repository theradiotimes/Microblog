from app.schemas.error import ErrorResponse

ERROR_RESPONSES = {
    400: {"model": ErrorResponse, "description": "некорректный запрос"},
    401: {"model": ErrorResponse, "description": "необходима авторизация"},
    403: {"model": ErrorResponse, "description": "оступ запрещен"},
    404: {"model": ErrorResponse, "description": "ресурс не найден"},
    422: {"model": ErrorResponse, "description": "ошибка валидации"},
}
