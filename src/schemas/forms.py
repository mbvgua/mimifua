"""
Pydantic models for HTML form submissions.

FastAPI validates a ``Form()`` model before the route runs and answers with a
JSON 422 when it fails, which a browser cannot use. The API routes therefore
read the body themselves and validate it with these models, so the same
endpoint can re-render the form with inline errors or return structured JSON.

Messages raised here are shown directly to people, so they stay short and
friendly rather than technical.
"""

from __future__ import annotations

from pydantic import BaseModel, ConfigDict, ValidationInfo, field_validator

from src.data import SERVICE_OPTIONS
from src.utils.validators import valid_email, valid_phone


class FormModel(BaseModel):
    """Validate defaults too, so a missing field gets a friendly message."""

    model_config = ConfigDict(validate_default=True)


def _clean_email(value: str) -> str:
    address = (value or "").strip().lower()
    if not valid_email(address):
        raise ValueError("Enter a valid email address.")
    return address


def _clean_phone(value: str) -> str:
    phone = (value or "").strip()
    if not valid_phone(phone):
        raise ValueError("Enter a valid Kenyan mobile number.")
    return phone


class LoginForm(FormModel):
    email: str = ""
    password: str = ""
    csrf_token: str = ""
    next: str = "/dashboard"

    @field_validator("email")
    @classmethod
    def _email(cls, value: str) -> str:
        return _clean_email(value)

    @field_validator("password")
    @classmethod
    def _password(cls, value: str) -> str:
        if not value:
            raise ValueError("Enter your password.")
        return value


class RegisterForm(FormModel):
    name: str = ""
    email: str = ""
    phone: str = ""
    password: str = ""
    confirm_password: str = ""
    terms: str = ""
    csrf_token: str = ""

    @field_validator("name")
    @classmethod
    def _name(cls, value: str) -> str:
        name = (value or "").strip()
        if len(name) < 2:
            raise ValueError("Please enter your full name.")
        return name

    @field_validator("email")
    @classmethod
    def _email(cls, value: str) -> str:
        return _clean_email(value)

    @field_validator("phone")
    @classmethod
    def _phone(cls, value: str) -> str:
        return _clean_phone(value)

    @field_validator("password")
    @classmethod
    def _password(cls, value: str) -> str:
        if len(value or "") < 8:
            raise ValueError("Use at least 8 characters.")
        return value

    @field_validator("confirm_password")
    @classmethod
    def _passwords_match(cls, value: str, info: ValidationInfo) -> str:
        password = info.data.get("password", "")
        if value != password and (password or value):
            raise ValueError("The two passwords don't match.")
        return value

    @field_validator("terms")
    @classmethod
    def _terms(cls, value: str) -> str:
        if value != "on":
            raise ValueError("Please accept the service terms to continue.")
        return value


class ForgotPasswordForm(FormModel):
    email: str = ""
    csrf_token: str = ""

    @field_validator("email")
    @classmethod
    def _email(cls, value: str) -> str:
        return _clean_email(value)


class ContactForm(FormModel):
    name: str = ""
    email: str = ""
    phone: str = ""
    service: str = ""
    message: str = ""
    csrf_token: str = ""

    @field_validator("name")
    @classmethod
    def _name(cls, value: str) -> str:
        name = (value or "").strip()
        if len(name) < 2:
            raise ValueError("Please tell us your name.")
        return name

    @field_validator("email")
    @classmethod
    def _email(cls, value: str) -> str:
        return _clean_email(value)

    @field_validator("phone")
    @classmethod
    def _phone(cls, value: str) -> str:
        return _clean_phone(value)

    @field_validator("service")
    @classmethod
    def _service(cls, value: str) -> str:
        if value not in SERVICE_OPTIONS:
            raise ValueError("Choose the service you need.")
        return value

    @field_validator("message")
    @classmethod
    def _message(cls, value: str) -> str:
        message = (value or "").strip()
        if len(message) < 10:
            raise ValueError("Add a little more detail (at least 10 characters).")
        return message[:2000]


class NewsletterForm(FormModel):
    email: str = ""
    csrf_token: str = ""
    next_path: str = "/"

    @field_validator("email")
    @classmethod
    def _email(cls, value: str) -> str:
        return _clean_email(value)


class LogoutForm(FormModel):
    csrf_token: str = ""
