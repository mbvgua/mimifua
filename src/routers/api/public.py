"""
Public write endpoints shared by the HTML forms and JSON clients.

The GET pages live in ``src.routers.views.public``; these routes only accept
submissions so that every form can post to ``/api/...`` and still degrade to a
normal page render when JavaScript is unavailable.
"""

from __future__ import annotations

from fastapi import APIRouter, Depends, Request, status
from fastapi.responses import RedirectResponse
from sqlalchemy.ext.asyncio import AsyncSession

from src.data import SERVICE_OPTIONS
from src.database.config import get_db
from src.database.models import User
from src.routers.api.negotiation import (
    CSRF_ERROR,
    is_html_request,
    parse_form,
    parse_json,
    read_payload,
)
from src.schemas.forms import ContactForm, NewsletterForm
from src.schemas.public import ContactRequest, NewsletterRequest
from src.services.users import add_subscriber, save_message
from src.templating import flash, render
from src.utils.auth import get_current_user
from src.utils.csrf_tokens import safe_next_url, validate_csrf_token

router = APIRouter(prefix="/api", tags=["public"])


def _render_contact(
    request: Request,
    *,
    form: dict,
    errors: dict[str, str],
    user: User | None,
    status_code: int = status.HTTP_200_OK,
):
    return render(
        request,
        "pages/contact.html",
        page_title="Contact Us",
        service_options=SERVICE_OPTIONS,
        selected_plan="",
        form=form,
        errors=errors,
        user=user,
        status_code=status_code,
    )


@router.post("/contact", status_code=status.HTTP_201_CREATED)
async def contact(
    request: Request,
    db: AsyncSession = Depends(get_db),
    user: User | None = Depends(get_current_user),
):
    html = is_html_request(request)
    payload = await read_payload(request)

    if html:
        if not validate_csrf_token(request, str(payload.get("csrf_token", ""))):
            return _render_contact(
                request,
                form=payload,
                errors={"form": CSRF_ERROR},
                user=user,
                status_code=status.HTTP_400_BAD_REQUEST,
            )

        form, errors = parse_form(ContactForm, payload)
        if errors:
            return _render_contact(request, form=payload, errors=errors, user=user)

        await save_message(
            db,
            name=form.name,
            email=form.email,
            phone=form.phone,
            service=form.service,
            message=form.message,
            user_id=user.id if user else None,
        )
        flash(
            request,
            "Got it! Your message is with our team — we'll reply within one "
            "working day.",
            "success",
        )
        return RedirectResponse(
            "/contact-us", status_code=status.HTTP_303_SEE_OTHER
        )

    data = parse_json(ContactRequest, payload)
    await save_message(
        db,
        name=data.name,
        email=str(data.email),
        phone=data.phone,
        service=data.service,
        message=data.message,
        user_id=user.id if user else None,
    )
    return {"detail": "Message received"}


@router.post("/newsletter", status_code=status.HTTP_201_CREATED)
async def newsletter(request: Request, db: AsyncSession = Depends(get_db)):
    html = is_html_request(request)
    payload = await read_payload(request)

    if html:
        if not validate_csrf_token(request, str(payload.get("csrf_token", ""))):
            flash(request, CSRF_ERROR, "error")
            return RedirectResponse(
                safe_next_url(str(payload.get("next_path", "/")), "/"),
                status_code=status.HTTP_303_SEE_OTHER,
            )

        form, errors = parse_form(NewsletterForm, payload)
        if errors:
            flash(request, "That email doesn't look right. Try again?", "error")
        else:
            await add_subscriber(db, form.email)
            flash(
                request,
                "You're on the list. A little freshness is on its way.",
                "success",
            )

        return RedirectResponse(
            safe_next_url(str(payload.get("next_path", "/")), "/"),
            status_code=status.HTTP_303_SEE_OTHER,
        )

    data = parse_json(NewsletterRequest, payload)
    await add_subscriber(db, str(data.email))
    return {"detail": "Subscribed"}
