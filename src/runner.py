"""FastAPI application factory and lifecycle hooks."""

from collections.abc import AsyncGenerator
from contextlib import asynccontextmanager
from http.client import HTTPException

from fastapi import FastAPI, Request
from starlette.responses import JSONResponse

from api.routers import inventory, pages, uploads, ws
from core.config import settings
from db.base import Base
from db.seed import seed_if_empty
from db.session import SessionLocal, engine


def ensure_dirs() -> None:
    """Create required application directories if missing."""
    settings.src_dir.mkdir(parents=True, exist_ok=True)
    settings.logs_dir.mkdir(parents=True, exist_ok=True)
    settings.upload_dir.mkdir(parents=True, exist_ok=True)
    settings.export_dir.mkdir(parents=True, exist_ok=True)


def init_db() -> None:
    """Create tables and seed initial data when needed."""
    Base.metadata.create_all(bind=engine)
    db = SessionLocal()
    try:
        seed_if_empty(db)
    except Exception as e:
        print(f'[ERROR] error de inicialización {e}')
        db.close()


@asynccontextmanager
async def lifespan(_: FastAPI) -> AsyncGenerator[None]:
    """Initialize directories and database on application startup.

    Args:
        _: FastAPI application instance.
    """
    ensure_dirs()
    init_db()
    yield


app = FastAPI(lifespan=lifespan)
app.include_router(inventory.router)
app.include_router(uploads.router)
app.include_router(ws.router)
app.include_router(pages.router)


@app.exception_handler(HTTPException)
async def http_exception_handler(
    request: Request,
    exc: HTTPException,
) -> JSONResponse:
    """Return a custom JSON body for HTTP exceptions.

    Args:
        request: Incoming HTTP request.
        exc: Raised HTTP exception.

    Returns:
        JSONResponse: Structured error payload.
    """
    return JSONResponse(
        status_code=exc.status_code,
        content={
            'error': True,
            'status_code': exc.status_code,
            'message': exc.detail,
            'path': request.url.path,
        },
    )
