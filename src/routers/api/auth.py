"""
Authentication endpoints shared by the HTML forms and JSON clients.

A browser posts an ``application/x-www-form-urlencoded`` body and gets either
the originating page re-rendered with inline errors, or a ``303`` redirect
after a successful sign-in/sign-up. A JSON client posts ``application/json``
and gets the same rules expressed as status codes and a structured body.
"""

from __future__ import annotations

from fastapi import APIRouter, Depends, HTTPException, Request, status
from fastapi.responses import RedirectResponse, Response
from sqlalchemy.ext.asyncio import AsyncSession

from src.database.config import get_db
from src.database.models import User
from src.routers.api.negotiation import (
    CSRF_ERROR,
    is_html_request,
    parse_form,
    parse_json,
    read_payload,
)
from src.schemas.auth import ForgotPasswordRequest, LoginRequest, RegisterRequest
from src.schemas.forms import ForgotPasswordForm, LoginForm, LogoutForm, RegisterForm
from src.schemas.users import UserResponse
from src.services.users import create_user, get_user_by_email, unique_username
from src.templating import flash, render
from src.utils.auth import SESSION_USER_KEY, get_current_user
from src.utils.csrf_tokens import safe_next_url, validate_csrf_token
from src.utils.passwords import hash_password, verify_password

router = APIRouter(prefix="/api/auth", tags=["auth"])

# Keep the timing of a missing account close to a wrong password.
DUMMY_HASH = hash_password("mimifua-timing-guard")


def _render_login(
    request: Request,
    *,
    form: dict,
    errors: dict[str, str],
    next_url: str,
    status_code: int = status.HTTP_200_OK,
):
    return render(
        request,
        "auth/login.html",
        page_title="Sign in",
        next_url=safe_next_url(next_url),
        form=form,
        errors=errors,
        user=None,
        status_code=status_code,
    )


def _render_register(
    request: Request,
    *,
    form: dict,
    errors: dict[str, str],
    status_code: int = status.HTTP_200_OK,
):
    return render(
        request,
        "auth/register.html",
        page_title="Create an account",
        form=form,
        errors=errors,
        user=None,
        status_code=status_code,
    )


def _render_forgot_password(
    request: Request,
    *,
    form: dict,
    errors: dict[str, str],
    sent: bool,
    user: User | None,
    status_code: int = status.HTTP_200_OK,
):
    return render(
        request,
        "auth/forgot-password.html",
        page_title="Reset your password",
        form=form,
        errors=errors,
        sent=sent,
        user=user,
        status_code=status_code,
    )


@router.post("/login")
async def login(request: Request, db: AsyncSession = Depends(get_db)):
    html = is_html_request(request)
    payload = await read_payload(request)
    next_url = "/dashboard"

    if html:
        if not validate_csrf_token(request, str(payload.get("csrf_token", ""))):
            return _render_login(
                request,
                form=payload,
                errors={"form": CSRF_ERROR},
                next_url=str(payload.get("next", next_url)),
                status_code=status.HTTP_400_BAD_REQUEST,
            )

        form, errors = parse_form(LoginForm, payload)
        if errors:
            return _render_login(
                request,
                form=payload,
                errors=errors,
                next_url=str(payload.get("next", next_url)),
            )

        email = form.email
        password = form.password
        next_url = safe_next_url(form.next)
    else:
        data = parse_json(LoginRequest, payload)
        email = str(data.email)
        password = data.password

    account = await get_user_by_email(db, email)
    password_ok = verify_password(
        password, account.password_hash if account else DUMMY_HASH
    )

    if account is None or not password_ok or not account.is_active:
        if html:
            return _render_login(
                request,
                form=payload,
                errors={"form": "That email and password combination doesn't match."},
                next_url=next_url,
            )
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid email or password",
        )

    request.session.clear()
    request.session[SESSION_USER_KEY] = str(account.id)

    if html:
        flash(request, f"Welcome back, {account.first_name}.", "success")
        return RedirectResponse(next_url, status_code=status.HTTP_303_SEE_OTHER)

    return UserResponse.model_validate(account)


@router.post("/register", status_code=status.HTTP_201_CREATED)
async def register(request: Request, db: AsyncSession = Depends(get_db)):
    html = is_html_request(request)
    payload = await read_payload(request)

    if html:
        if not validate_csrf_token(request, str(payload.get("csrf_token", ""))):
            return _render_register(
                request,
                form=payload,
                errors={"form": CSRF_ERROR},
                status_code=status.HTTP_400_BAD_REQUEST,
            )

        form, errors = parse_form(RegisterForm, payload)
        if not errors and await get_user_by_email(db, form.email):
            errors["email"] = (
                "An account with this email already exists. Try signing in."
            )
        if errors:
            return _render_register(request, form=payload, errors=errors)

        account = await create_user(
            db,
            username=await unique_username(db, form.name),
            email=form.email,
            phone=form.phone,
            password_hash=hash_password(form.password),
        )

        request.session.clear()
        request.session[SESSION_USER_KEY] = str(account.id)
        flash(
            request,
            "Account created. Book your first pickup when you're ready.",
            "success",
        )
        return RedirectResponse("/dashboard", status_code=status.HTTP_303_SEE_OTHER)

    data = parse_json(RegisterRequest, payload)
    if await get_user_by_email(db, str(data.email)):
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="An account with this email already exists",
        )

    account = await create_user(
        db,
        username=await unique_username(db, data.username),
        email=str(data.email),
        phone=data.phone,
        password_hash=hash_password(data.password),
    )

    request.session.clear()
    request.session[SESSION_USER_KEY] = str(account.id)
    return UserResponse.model_validate(account)


@router.post("/forgot-password")
async def forgot_password(
    request: Request,
    user: User | None = Depends(get_current_user),
):
    html = is_html_request(request)
    payload = await read_payload(request)

    if html:
        if not validate_csrf_token(request, str(payload.get("csrf_token", ""))):
            return _render_forgot_password(
                request,
                form=payload,
                errors={"form": CSRF_ERROR},
                sent=False,
                user=user,
                status_code=status.HTTP_400_BAD_REQUEST,
            )

        form, errors = parse_form(ForgotPasswordForm, payload)
        if errors:
            return _render_forgot_password(
                request,
                form=payload,
                errors=errors,
                sent=False,
                user=user,
            )

        return _render_forgot_password(
            request,
            form={"email": form.email},
            errors={},
            sent=True,
            user=user,
        )

    data = parse_json(ForgotPasswordRequest, payload)
    return {
        "detail": (
            "If an account exists for "
            f"{data.email}, a reset link is on its way."
        )
    }


@router.post("/logout", status_code=status.HTTP_204_NO_CONTENT)
async def logout(request: Request):
    if is_html_request(request):
        payload = await read_payload(request)
        form, errors = parse_form(LogoutForm, payload)

        if errors or form is None or not validate_csrf_token(request, form.csrf_token):
            flash(request, CSRF_ERROR, "error")
            return RedirectResponse("/", status_code=status.HTTP_303_SEE_OTHER)

        request.session.clear()
        flash(request, "Signed out.", "info")
        return RedirectResponse("/", status_code=status.HTTP_303_SEE_OTHER)

    request.session.clear()
    return Response(status_code=status.HTTP_204_NO_CONTENT)
