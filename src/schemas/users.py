"""
define the schemas for the user domain. Includes:
    - UserRole
    - UserBase
    - UserCreate
    - UserUpdate
    - UserResponse
    - UserPasswordChange
"""

from datetime import datetime
from enum import Enum
import uuid

from pydantic import BaseModel, ConfigDict, EmailStr, Field, field_validator


class UserRole(str, Enum):
    """
    roles defined for each user. Include:
        - USER      : prospective/existing customer
        - ATTENDANT : hired worker at a specific shop
        - ADMIN     : full system configuration and overview
    """

    USER = "user"
    ATTENDANT = "attendant"
    ADMIN = "admin"


class UserBase(BaseModel):
    username: str = Field(min_length=3, max_length=50)
    email: EmailStr
    role: UserRole = UserRole.USER


class UserCreate(UserBase):
    password: str = Field(min_length=8)

    @field_validator("username")
    @classmethod
    def strip_username(cls, v: str) -> str:
        cleaned = v.strip()
        if not cleaned:
            raise ValueError("username cannot be blank")
        return cleaned


class UserUpdate(BaseModel):
    username: str | None = Field(default=None, min_length=3, max_length=50)
    email: EmailStr | None = Field(default=None)

    @field_validator("username")
    @classmethod
    def strip_username(cls, v: str) -> str:
        cleaned = v.strip()
        if not cleaned:
            raise ValueError("username cannot be blank")
        return cleaned


class UserResponse(UserBase):
    model_config = ConfigDict(from_attributes=True)

    id: uuid.UUID
    is_active: bool
    created_at: datetime


class UserPasswordChange(UserBase):
    current_password: str
    new_password: str = Field(min_length=8)
