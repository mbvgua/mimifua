"""
HTML authentication pages.

The matching POST endpoints live in ``src.routers.api.auth``; every form on
these pages posts straight to ``/api/auth/...`` so the site works without
JavaScript while JSON clients share the same business rules.
"""

from __future__ import annotations

from fastapi import APIRouter, Depends, Request, status
from fastapi.responses import RedirectResponse

from src.database.models import User
from src.templating import render
from src.utils.auth import get_current_user
from src.utils.csrf_tokens import safe_next_url

router = APIRouter(prefix="/auth")


@router.get("")
@router.get("/")
def _login_redirect():
    return RedirectResponse("/auth/login", status_code=307)


@router.get("/login")
def login(
    request: Request,
    next: str = "/dashboard",
    user: User | None = Depends(get_current_user),
):
    if user is not None:
        return RedirectResponse(
            "/dashboard",
            status_code=status.HTTP_303_SEE_OTHER,
        )

    return render(
        request,
        "auth/login.html",
        page_title="Sign in",
        next_url=safe_next_url(next),
        form={},
        errors={},
        user=None,
    )


@router.get("/register")
def register(request: Request, user: User | None = Depends(get_current_user)):
    if user is not None:
        return RedirectResponse("/dashboard", status_code=status.HTTP_303_SEE_OTHER)

    return render(
        request,
        "auth/register.html",
        page_title="Create an account",
        form={},
        errors={},
        user=None,
    )


@router.get("/forgot-password")
def forgot_password(
    request: Request,
    user: User | None = Depends(get_current_user),
):
    return render(
        request,
        "auth/forgot-password.html",
        page_title="Reset your password",
        form={},
        errors={},
        sent=False,
        user=user,
    )
