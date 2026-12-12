"""
Small security helpers shared by the HTML and JSON routes.

this module is the convenience layer the routers import so they do not need to
know where each helper lives.
"""

import secrets
import hmac

from fastapi import Request

CSRF_SESSION_KEY = "_csrf_token"


def safe_next_url(value: str | None, fallback: str = "/dashboard") -> str:
    """Only allow local redirects so ``?next=`` cannot become an open redirect."""

    if value and value.startswith("/") and not value.startswith("//"):
        return value

    return fallback


def generate_csrf_token(request: Request) -> str:
    token = request.session.get(CSRF_SESSION_KEY)
    if not token:
        token = secrets.token_urlsafe(32)
        request.session[CSRF_SESSION_KEY] = token
    return token


def validate_csrf_token(request: Request, submitted_token: str) -> bool:
    expected = request.session.get(CSRF_SESSION_KEY, "")
    return bool(expected) and hmac.compare_digest(expected, submitted_token)
