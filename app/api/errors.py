import logging

from fastapi import HTTPException, Request
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse

from app.schemas.error import ErrorResponse

logger = logging.getLogger(__name__)


async def http_exception_handler(
    _request: Request, exception: HTTPException
) -> JSONResponse:
    """преобразование http-ошибки в json формат"""
    error = ErrorResponse(
        error_type="HTTPException", error_message=str(exception.detail)
    )

    return JSONResponse(
        status_code=exception.status_code,
        content=error.model_dump(),
        headers=exception.headers,
    )


async def validation_exception_handler(
    _request: Request, exception: RequestValidationError
) -> JSONResponse:
    """преобразование ошибки валидации в json формат"""
    error = ErrorResponse(error_type="ValidationError", error_message=str(exception))

    return JSONResponse(status_code=422, content=error.model_dump())


async def unhandled_exception_handler(
    _request: Request, exception: Exception
) -> JSONResponse:
    """обработка непредвиденной ошибки"""
    logger.error(
        "unhandled exception",
        exc_info=(type(exception), exception, exception.__traceback__),
    )

    error = ErrorResponse(
        error_type="InternalServerError", error_message="internal error"
    )
    return JSONResponse(status_code=500, content=error.model_dump())
