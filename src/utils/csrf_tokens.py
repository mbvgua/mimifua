"""
CSRF token helpers
"""

import secrets
import hmac

from fastapi import Request

CSRF_SESSION_KEY = "_csrf_token"


def generate_csrf_token(request: Request) -> str:
    token = request.session.get(CSRF_SESSION_KEY)
    if not token:
        token = secrets.token_urlsafe(32)
        request.session[CSRF_SESSION_KEY] = token
    return token


def validate_csrf_token(request: Request, submitted_token: str) -> bool:
    expected = request.session.get(CSRF_SESSION_KEY, "")
    return bool(expected) and hmac.compare_digest(expected, submitted_token)
