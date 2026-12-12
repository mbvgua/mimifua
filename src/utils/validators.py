"""Shared form validation helpers."""

from __future__ import annotations

import re

EMAIL_RE = re.compile(r"^[^@\s]+@[^@\s]+\.[^@\s]{2,}$")
PHONE_RE = re.compile(r"^(?:\+?254|0)?[17]\d{8}$")


def clean(value: str | None, *, limit: int = 2000) -> str:
    return (value or "").strip()[:limit]


def valid_email(value: str) -> bool:
    return bool(EMAIL_RE.fullmatch(value))


def valid_phone(value: str) -> bool:
    """Kenyan mobile numbers, accepted in local or international format."""
    if not value:
        return True

    # remove all whitespaces, leaving a continous number
    digits = re.sub(r"[\s()\-]", "", value)

    return bool(PHONE_RE.fullmatch(digits))
