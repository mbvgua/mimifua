"""
Renders the public pages within the application. These are accessed by all
users within that randomly visit the applications website. Not
authorization/authenticationof any kind is required to view the defined URL's.
"""

from __future__ import annotations

from fastapi import APIRouter, Form, HTTPException, Request
from fastapi.responses import RedirectResponse

from src.data import (
    ADDONS,
    FAQ_CATEGORIES,
    FAQS,
    HERO,
    PLANS,
    SERVICE_OPTIONS,
    SERVICES,
    STATS,
    STEPS,
    TEAM,
    TESTIMONIALS,
    TICKER,
    TIMELINE,
    VALUES,
)
from src.utils.validators import clean, valid_email, valid_phone
from src.templating import flash, render

router = APIRouter()


@router.get("/")
def home(request: Request):
    return render(
        request,
        "pages/home.html",
        page_title="Homepage",
        hero_eyebrow=HERO["eyebrow"],
        hero_image=HERO["image"],
        hero_image_alt=HERO["image_alt"],
        hero_detail_image=HERO["detail_image"],
        hero_detail_alt=HERO["detail_alt"],
        ticker=TICKER,
        services=SERVICES,
        steps=STEPS,
        stats=STATS,
        testimonials=TESTIMONIALS,
        faqs=FAQS[:6],
    )


@router.get("/about-us")
def about(request: Request):
    return render(
        request,
        "pages/about.html",
        page_title="About Us",
        values=VALUES,
        stats=STATS,
        team=TEAM,
        timeline=TIMELINE,
    )


@router.get("/services")
def services(request: Request):
    return render(
        request,
        "pages/services.html",
        page_title="Services",
        services=SERVICES,
        plans=PLANS,
        addons=ADDONS,
        faqs=FAQS[:5],
    )


@router.get("/faqs")
def faqs_page(request: Request):
    return render(
        request,
        "pages/faqs.html",
        page_title="FAQs",
        faqs=FAQS,
        categories=FAQ_CATEGORIES,
    )


@router.get("/contact-us")
def contact(request: Request, plan: str = "", service: str = ""):
    form = {}
    if service in SERVICE_OPTIONS:
        form["service"] = service

    return render(
        request,
        "pages/contact.html",
        page_title="Contact Us",
        service_options=SERVICE_OPTIONS,
        selected_plan=plan,
        form=form,
        errors={},
    )


# --- POST


@router.post("/contact-us")
def contact_submit(
    request: Request,
    name: str = Form(""),
    email: str = Form(""),
    phone: str = Form(""),
    service: str = Form(""),
    message: str = Form(""),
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
        "service": clean(service, limit=80),
        "message": clean(message, limit=2000),
    }
    errors: dict[str, str] = {}

    if len(form["name"]) < 2:
        errors["name"] = "Please tell us your name."
    if not valid_email(form["email"]):
        errors["email"] = "Enter a valid email address."
    if not valid_phone(form["phone"]):
        errors["phone"] = "Enter a valid Kenyan mobile number."
    if form["service"] not in SERVICE_OPTIONS:
        errors["service"] = "Choose the service you need."
    if len(form["message"]) < 10:
        errors["message"] = "Add a little more detail (at least 10 characters)."

    if errors:
        return render(
            request,
            "pages/contact.html",
            page_title="Contact us",
            service_options=SERVICE_OPTIONS,
            selected_plan="",
            form=form,
            errors=errors,
        )

    save_message(
        name=form["name"],
        email=form["email"],
        phone=form["phone"],
        service=form["service"],
        message=form["message"],
    )
    flash(
        request,
        "Got it! Your message is with our team — we'll reply within one working day.",
        "success",
    )
    return RedirectResponse("/contact-us", status_code=303)


@router.post("/newsletter")
def newsletter_subscribe(
    request: Request,
    email: str = Form(""),
    csrf_token: str = Form(""),
    next_path: str = Form("/"),
):
    if not csrf_token_is_valid(request, csrf_token):
        raise HTTPException(
            status_code=400,
            detail="Your form session expired. Please refresh and try again.",
        )

    cleaned = clean(email, limit=160).lower()
    if not valid_email(cleaned):
        flash(request, "That email doesn't look right. Try again?", "error")
    else:
        add_subscriber(cleaned)
        flash(
            request, "You're on the list. A little freshness is on its way.", "success"
        )

    return RedirectResponse(safe_next_url(next_path, "/"), status_code=303)
