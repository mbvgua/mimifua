"""
Public pages: home, about, services, FAQs and contact.

Their matching form submissions live in ``src.routers.api.public`` so the
browser can use plain HTML forms while JSON clients hit the same endpoints.
"""

from __future__ import annotations

from fastapi import APIRouter, Depends, Request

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
from src.database.models import User
from src.templating import render
from src.utils.auth import get_current_user

router = APIRouter(tags=["pages"])


@router.get("/")
def home(request: Request, user: User | None = Depends(get_current_user)):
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
        user=user,
    )


@router.get("/about-us")
def about(request: Request, user: User | None = Depends(get_current_user)):
    return render(
        request,
        "pages/about.html",
        page_title="About Us",
        values=VALUES,
        stats=STATS,
        team=TEAM,
        timeline=TIMELINE,
        user=user,
    )


@router.get("/our-services")
@router.get("/services")
def services(request: Request, user: User | None = Depends(get_current_user)):
    return render(
        request,
        "pages/services.html",
        page_title="Services",
        services=SERVICES,
        plans=PLANS,
        addons=ADDONS,
        faqs=FAQS[:5],
        user=user,
    )


@router.get("/faqs")
def faqs(request: Request, user: User | None = Depends(get_current_user)):
    return render(
        request,
        "pages/faqs.html",
        page_title="FAQs",
        faqs=FAQS,
        categories=FAQ_CATEGORIES,
        user=user,
    )


@router.get("/contact-us")
def contact(
    request: Request,
    plan: str = "",
    service: str = "",
    user: User | None = Depends(get_current_user),
):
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
        user=user,
    )
