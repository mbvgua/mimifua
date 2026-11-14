from __future__ import annotations

from fastapi import APIRouter, Form, HTTPException, Request
from fastapi.responses import RedirectResponse

from src.security import (
    csrf_token_is_valid,
    hash_password,
    safe_next_url,
    verify_password,
)

from src.utils.csrf_tokens import validate_csrf_token
from src.utils.validators import clean, valid_email, valid_phone
from src.web import current_user, flash, render

router = APIRouter(prefix="/auth")
dashboard_router = APIRouter()


@router.post("/signin")
def signin_submit(
    request: Request,
    email: str = Form(""),
    password: str = Form(""),
    csrf_token: str = Form(""),
    next: str = Form("/dashboard"),
):
    if not csrf_token_is_valid(request, csrf_token):
        raise HTTPException(
            status_code=400,
            detail="Your form session expired. Please refresh and try again.",
        )

    form = {"email": clean(email, limit=160).lower()}
    errors: dict[str, str] = {}
    user = get_user_by_email(form["email"]) if form["email"] else None

    # Always run one hash comparison so missing accounts don't respond faster.
    password_ok = verify_password(
        password, user["password_hash"] if user else DUMMY_HASH
    )
    if not user or not password_ok:
        errors["form"] = "That email and password combination doesn't match."
        return render(
            request,
            "auth/signin.html",
            page_title="Sign in",
            next_url=safe_next_url(next),
            form=form,
            errors=errors,
        )

    request.session.clear()
    request.session["user_email"] = user["email"]
    request.session["user_name"] = user["name"]
    flash(
        request,
        f"Welcome back, {user['name'].split()[0]}. Let's get things fresh.",
        "success",
    )
    return RedirectResponse(safe_next_url(next), status_code=303)


@router.post("/signup")
def signup_submit(
    request: Request,
    name: str = Form(""),
    email: str = Form(""),
    phone: str = Form(""),
    password: str = Form(""),
    confirm_password: str = Form(""),
    terms: str = Form(""),
    csrf_token: str = Form(""),
):
    if not csrf_token_is_valid(request, csrf_token):
        raise HTTPException(
            status_code=400,
            detail="Your form session expired. Please refresh and try again.",
        )

    form = {
        "name": clean(name, limit=80),
        "email": clean(email, limit=160).lower(),
        "phone": clean(phone, limit=30),
    }
    errors: dict[str, str] = {}

    if len(form["name"]) < 2:
        errors["name"] = "Please enter your full name."
    if not valid_email(form["email"]):
        errors["email"] = "Enter a valid email address."
    if not valid_phone(form["phone"]):
        errors["phone"] = "Enter a valid Kenyan mobile number."
    if len(password) < 8:
        errors["password"] = "Use at least 8 characters."
    if password != confirm_password:
        errors["confirm_password"] = "The two passwords don't match."
    if terms != "on":
        errors["terms"] = "Please accept the service terms to continue."

    if not errors and get_user_by_email(form["email"]):
        errors["email"] = "An account with this email already exists. Try signing in."

    if errors:
        return render(
            request,
            "auth/signup.html",
            page_title="Create an account",
            form=form,
            errors=errors,
        )

    try:
        create_user(
            name=form["name"],
            email=form["email"],
            phone=form["phone"],
            password_hash=hash_password(password),
        )
    except sqlite3.IntegrityError:
        errors["email"] = "An account with this email already exists. Try signing in."
        return render(
            request,
            "auth/signup.html",
            page_title="Create an account",
            form=form,
            errors=errors,
        )

    request.session.clear()
    request.session["user_email"] = form["email"]
    request.session["user_name"] = form["name"]
    flash(request, "You're in! Your basket is ready for its first pickup.", "success")
    return RedirectResponse("/dashboard", status_code=303)


@router.post("/forgot-password")
def forgot_password_submit(
    request: Request,
    email: str = Form(""),
    csrf_token: str = Form(""),
):
    if not csrf_token_is_valid(request, csrf_token):
        raise HTTPException(
            status_code=400,
            detail="Your form session expired. Please refresh and try again.",
        )

    form = {"email": clean(email, limit=160).lower()}
    if not valid_email(form["email"]):
        return render(
            request,
            "auth/forgot-password.html",
            page_title="Reset your password",
            form=form,
            errors={"email": "Enter the email address you signed up with."},
            sent=False,
        )

    return render(
        request,
        "auth/forgot-password.html",
        page_title="Reset your password",
        form=form,
        errors={},
        sent=True,
    )


@router.post("/signout")
def signout(request: Request, csrf_token: str = Form("")):
    if not csrf_token_is_valid(request, csrf_token):
        raise HTTPException(
            status_code=400,
            detail="Your form session expired. Please refresh and try again.",
        )
    request.session.clear()
    flash(request, "Signed out. Your clothes will keep until next time.", "info")
    return RedirectResponse("/", status_code=303)
