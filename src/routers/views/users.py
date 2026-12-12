"""Signed-in customer pages."""

from __future__ import annotations

from datetime import datetime, timedelta, timezone

from fastapi import APIRouter, Depends, Request
from fastapi.responses import RedirectResponse

from src.data import DASHBOARD_ORDERS, DASHBOARD_STATS
from src.database.models import User
from src.templating import render
from src.utils.auth import get_current_user

router = APIRouter()


@router.get("/dashboard")
def dashboard(request: Request, user: User | None = Depends(get_current_user)):
    if user is None:
        return RedirectResponse("/auth/login?next=/dashboard", status_code=303)

    nairobi_hour = (datetime.now(timezone.utc).hour + 3) % 24
    if nairobi_hour < 12:
        greeting = "Good morning"
    elif nairobi_hour < 17:
        greeting = "Good afternoon"
    else:
        greeting = "Good evening"

    next_pickup = (datetime.now(timezone.utc) + timedelta(days=1)).strftime(
        "%A, %d %B"
    )

    return render(
        request,
        "pages/dashboard.html",
        page_title="Your dashboard",
        greeting=greeting,
        first_name=user.first_name,
        next_pickup=next_pickup,
        orders=DASHBOARD_ORDERS,
        stats=DASHBOARD_STATS,
        club_used=34,
        club_total=40,
        user=user,
    )
