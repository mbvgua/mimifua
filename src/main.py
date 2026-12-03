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
from src.database.config import engine, init_db
from src.templating import render
from src.utils.auth import resolve_session_user

settings = get_settings()


@asynccontextmanager
async def lifespan(_app: FastAPI):
    """Create the schema before the first request."""

    # startup
    await init_db()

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
        redoc_url=None if settings.is_production else "/redoc",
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

    # HTML pages and JSON endpoints have separate routers but share services.
    from src.routers.api import admin as admin_api
    from src.routers.api import auth as auth_api
    from src.routers.api import public as public_api
    from src.routers.api import users as users_api
    from src.routers.views import admin as admin_views
    from src.routers.views import auth as auth_views
    from src.routers.views import public as public_views
    from src.routers.views import users as users_views

    app.include_router(public_views.router)
    app.include_router(auth_views.router)
    app.include_router(users_views.router)
    app.include_router(admin_views.router)
    app.include_router(auth_api.router)
    app.include_router(public_api.router)
    app.include_router(users_api.router)
    app.include_router(admin_api.router)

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
    @app.get("/healthz", include_in_schema=False)
    def health():
        return {"status": "ok"}

    @app.exception_handler(StarletteHTTPException)
    async def http_exception_handler(request: Request, exc: StarletteHTTPException):
        if exc.status_code == 404:
            user = await resolve_session_user(request)
            return render(
                request,
                "errors/404.html",
                page_title="Page not found",
                meta_description="That page is not here. Let's get you back to clean laundry.",
                status_code=404,
                user=user,
            )

        return JSONResponse(
            {"detail": exc.detail},
            status_code=exc.status_code,
            headers=exc.headers,
        )

    return app


app = create_app()
