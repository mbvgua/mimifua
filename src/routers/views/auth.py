"""
Render pages associated with authentication/authorization logic,mainly the
login, logout and forgot-password pages.
"""

from __future__ import annotations

from fastapi import APIRouter, Request
from fastapi.responses import RedirectResponse

from src.utils.auth import get_current_user
from src.templating import flash, render

router = APIRouter(prefix="/auth")


def _safe_next_url(value: str | None, fallback: str = "/dashboard") -> str:
    """Only allow local redirects so ?next= cannot become an open redirect."""
    if value and value.startswith("/") and not value.startswith("//"):
        return value
    return fallback


@router.get("")
@router.get("/")
def auth_index():
    return RedirectResponse(
        "/auth/login",
        status_code=307,
    )


@router.get("/login")
def login(request: Request, next: str = "/dashboard"):
    if get_current_user(request):
        return RedirectResponse("/dashboard", status_code=303)

    return render(
        request,
        "auth/login.html",
        page_title="Login to your Account",
        next_url=_safe_next_url(next),
        form={},
        errors={},
    )


@router.get("/register")
def register(request: Request):
    if get_current_user(request):
        return RedirectResponse("/dashboard", status_code=303)

    return render(
        request,
        "auth/register.html",
        page_title="Register an Account",
        form={},
        errors={},
    )


@router.get("/forgot-password")
def forgot_password(request: Request):
    return render(
        request,
        "auth/forgot-password.html",
        page_title="Reset your password",
        form={},
        errors={},
        sent=False,
    )
