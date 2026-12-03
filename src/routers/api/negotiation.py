"""
Content negotiation and validation for endpoints shared by HTML and JSON.

Plain HTML forms can only submit ``GET`` and ``POST`` with an
``application/x-www-form-urlencoded`` or ``multipart/form-data`` body. JSON
clients (and the future mobile app) use ``application/json``. These helpers
read whichever arrives and validate it against the right Pydantic model, so one
route can answer both without duplicating the business rules.
"""

from __future__ import annotations

from typing import Any, TypeVar

from fastapi import HTTPException, Request, status
from pydantic import BaseModel, ValidationError

FORM_CONTENT_TYPES = {
    "application/x-www-form-urlencoded",
    "multipart/form-data",
}

ModelT = TypeVar("ModelT", bound=BaseModel)

CSRF_ERROR = "Your form session expired. Please refresh and try again."

_VALUE_ERROR_PREFIX = "Value error, "


def is_html_request(request: Request) -> bool:
    """True when the browser submitted a form rather than a JSON payload."""

    content_type = (
        request.headers.get("content-type", "").split(";", 1)[0].strip().lower()
    )
    return content_type in FORM_CONTENT_TYPES


async def read_payload(request: Request) -> dict[str, Any]:
    """Return the submitted fields as a plain mapping.

    A malformed JSON body is a client error we cannot show inline, so it
    becomes a ``400`` rather than a Pydantic validation failure.
    """

    if is_html_request(request):
        form = await request.form()
        return {key: str(value) for key, value in form.items()}

    try:
        payload = await request.json()
    except Exception as exc:  # noqa: BLE001 - the decoder raises several types
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Malformed JSON body",
        ) from exc

    if not isinstance(payload, dict):
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Expected a JSON object",
        )

    return payload


def parse_form(
    model: type[ModelT], payload: dict[str, Any]
) -> tuple[ModelT | None, dict[str, str]]:
    """Validate a form body, returning the model or a field -> message map."""

    try:
        return model.model_validate(payload), {}
    except ValidationError as exc:
        return None, _form_errors(exc)


def parse_json(model: type[ModelT], payload: dict[str, Any]) -> ModelT:
    """Validate a JSON body, raising a structured ``422`` when it fails."""

    try:
        return model.model_validate(payload)
    except ValidationError as exc:
        raise HTTPException(
            status_code=status.HTTP_422_UNPROCESSABLE_CONTENT,
            detail=_json_errors(exc),
        ) from exc


def _message(error: dict[str, Any]) -> str:
    message = str(error["msg"])
    if message.startswith(_VALUE_ERROR_PREFIX):
        return message[len(_VALUE_ERROR_PREFIX) :]
    return message


def _form_errors(exc: ValidationError) -> dict[str, str]:
    errors: dict[str, str] = {}
    for error in exc.errors():
        location = error.get("loc") or ()
        field = str(location[0]) if location else "form"
        errors.setdefault(field, _message(error))
    return errors


def _json_errors(exc: ValidationError) -> list[dict[str, Any]]:
    return [
        {
            "loc": ["body", *(str(part) for part in error.get("loc", ()))],
            "msg": _message(error),
            "type": error.get("type", "value_error"),
        }
        for error in exc.errors()
    ]
