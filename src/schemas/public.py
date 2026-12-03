"""Request bodies for the JSON public endpoints."""

from __future__ import annotations

from pydantic import BaseModel, EmailStr, Field, field_validator

from src.data import SERVICE_OPTIONS
from src.utils.validators import valid_phone


class ContactRequest(BaseModel):
    name: str = Field(min_length=2, max_length=80)
    email: EmailStr
    phone: str = ""
    service: str
    message: str = Field(min_length=10, max_length=2000)

    @field_validator("phone")
    @classmethod
    def _phone(cls, value: str) -> str:
        phone = (value or "").strip()
        if not valid_phone(phone):
            raise ValueError("Enter a valid Kenyan mobile number.")
        return phone

    @field_validator("service")
    @classmethod
    def _service(cls, value: str) -> str:
        if value not in SERVICE_OPTIONS:
            raise ValueError("Choose a valid service.")
        return value


class NewsletterRequest(BaseModel):
    email: EmailStr
