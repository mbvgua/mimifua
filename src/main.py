"""FastAPI application factory for MimiFua."""

from __future__ import annotations

from contextlib import asynccontextmanager

from fastapi import FastAPI, Request
from fastapi.middleware.gzip import GZipMiddleware
from fastapi.responses import JSONResponse
from starlette.exceptions import HTTPException as StarletteHTTPException
from starlette.middleware.sessions import SessionMiddleware
from starlette.staticfiles import StaticFiles

from src.config import get_settings
from src.database.config import get_db, engine
from src.templating import render

settings = get_settings()


@asynccontextmanager
async def lifespan(_app: FastAPI):
    """
    modern method in FastAPI in that handles application startup/shutdown.

    tables are created here rather than at import time. create_all is additive
    only - it will not alter an existing table, so a schema change needs either
    a fresh database or a migration tool.
    """
    # startup
    get_db()

    yield

    # shutdown
    await engine.dispose()


def create_app() -> FastAPI:
    app = FastAPI(
        title=settings.app_name,
        description="Laundry and dry-cleaning services in Nairobi.",
        version="2.0.0",
        lifespan=lifespan,
        docs_url=None if settings.is_production else "/docs",
        redoc_url=None,
    )

    app.add_middleware(
        SessionMiddleware,
        secret_key=settings.secret_key.get_secret_value(),
        session_cookie=settings.session_cookie,
        max_age=settings.session_max_age,
        same_site="lax",
        https_only=(
            settings.secure_https_cookies_only if settings.is_production else False
        ),
    )
    app.add_middleware(GZipMiddleware, minimum_size=600)

    app.mount("/static", StaticFiles(directory=settings.static_dir), name="static")

    # import and register routers
    from src.routers import auth, pages, dashboard

    app.include_router(pages.router)
    app.include_router(auth.router)
    app.include_router(dashboard.router)

    @app.middleware("http")
    async def security_headers(request: Request, call_next):
        response = await call_next(request)
        response.headers.setdefault("X-Content-Type-Options", "nosniff")
        response.headers.setdefault("X-Frame-Options", "SAMEORIGIN")
        response.headers.setdefault(
            "Referrer-Policy", "strict-origin-when-cross-origin"
        )
        response.headers.setdefault(
            "Permissions-Policy", "camera=(), microphone=(), geolocation=()"
        )
        return response

    @app.get("/health", include_in_schema=False)
    def health():
        return {"status": "ok"}

    @app.exception_handler(StarletteHTTPException)
    async def http_exception_handler(request: Request, exc: StarletteHTTPException):
        if exc.status_code == 404:
            return render(
                request,
                "errors/404.html",
                page_title="Page not found",
                meta_description="That page has gone missing. Let's get you back to fresh laundry.",
                status_code=404,
            )
        return JSONResponse(
            {"detail": exc.detail},
            status_code=exc.status_code,
            headers=exc.headers,
        )

    return app


app = create_app()
