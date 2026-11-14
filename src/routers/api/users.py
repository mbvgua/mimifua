from __future__ import annotations

from datetime import datetime, timedelta, timezone

from fastapi import APIRouter, Request
from fastapi.responses import RedirectResponse

from src.data import DASHBOARD_ORDERS, DASHBOARD_STATS
from src.security import (
    hash_password,
)
from src.web import current_user, flash, render

router = APIRouter()

DUMMY_HASH = hash_password("mimifua-timing-guard")


def _dashboard_redirect() -> RedirectResponse:
    return RedirectResponse("/auth/signin?next=/dashboard", status_code=303)


@router.get("/dashboard")
def dashboard(request: Request):
    user = current_user(request)
    if not user:
        flash(request, "Please sign in to see your laundry dashboard.", "info")
        return _dashboard_redirect()

    nairobi_hour = (datetime.now(timezone.utc).hour + 3) % 24
    if nairobi_hour < 12:
        greeting = "Good morning"
    elif nairobi_hour < 17:
        greeting = "Good afternoon"
    else:
        greeting = "Good evening"

    first_name = user["name"].split()[0]
    next_pickup = (datetime.now(timezone.utc) + timedelta(days=1)).strftime("%A, %d %B")

    return render(
        request,
        "pages/dashboard.html",
        page_title="Your dashboard",
        greeting=greeting,
        first_name=first_name,
        next_pickup=next_pickup,
        orders=DASHBOARD_ORDERS,
        stats=DASHBOARD_STATS,
        club_used=34,
        club_total=40,
    )
