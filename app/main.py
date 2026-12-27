from fastapi import FastAPI, HTTPException
from fastapi.exceptions import RequestValidationError
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles

from app.api.errors import (
    http_exception_handler,
    unhandled_exception_handler,
    validation_exception_handler,
)
from app.api.media import router as media_router
from app.api.tweets import router as tweets_router
from app.api.users import router as users_router

app = FastAPI(
    title="Microblog API",
    description="microblogging service",
    version="0.1.0",
)
app.add_exception_handler(
    HTTPException,
    http_exception_handler,  # type: ignore[arg-type]
)

app.add_exception_handler(
    RequestValidationError,
    validation_exception_handler,  # type: ignore[arg-type]
)
app.add_exception_handler(Exception, unhandled_exception_handler)

app.include_router(users_router)
app.include_router(tweets_router)
app.include_router(media_router)
app.mount("/uploads", StaticFiles(directory="uploads", check_dir=False), name="uploads")

app.mount("/css", StaticFiles(directory="frontend/css"), name="frontend-css")
app.mount("/js", StaticFiles(directory="frontend/js"), name="frontend-js")


@app.get("/", include_in_schema=False)
@app.get("/login", include_in_schema=False)
async def front_index() -> FileResponse:
    """главная страница приложения"""
    return FileResponse("frontend/index.html")


@app.get("/favicon.ico", include_in_schema=False)
async def front_favicon() -> FileResponse:
    """иконка сайта"""
    return FileResponse("frontend/favicon.ico")
