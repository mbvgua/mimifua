"""Request bodies for the JSON authentication endpoints."""

from __future__ import annotations

from pydantic import BaseModel, EmailStr, Field, field_validator


class LoginRequest(BaseModel):
    email: EmailStr
    password: str


class RegisterRequest(BaseModel):
    username: str = Field(min_length=3, max_length=50)
    email: EmailStr
    phone: str = ""
    password: str = Field(min_length=8)

    @field_validator("username")
    @classmethod
    def _strip_username(cls, value: str) -> str:
        username = value.strip()
        if not username:
            raise ValueError("username cannot be blank")
        return username


class ForgotPasswordRequest(BaseModel):
    email: EmailStr
