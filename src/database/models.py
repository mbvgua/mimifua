"""
SQLAlchemy models for the MimiFua site.

The app only needs a few tables, so the models stay deliberately small:
users, contact messages and newsletter subscribers.
"""

from __future__ import annotations

import uuid
from datetime import UTC, datetime
from enum import Enum
from typing import Optional

from sqlalchemy import Boolean, DateTime, Enum as SAEnum, ForeignKey, String, Text, Uuid
from sqlalchemy.orm import Mapped, mapped_column, relationship

from src.config import get_settings
from src.database.config import Base
from src.schemas.users import UserRole

settings = get_settings()


def _enum_values(enum_cls: type[Enum]) -> list[str]:
    """Persist enum values ("user", "admin") instead of member names."""

    return [member.value for member in enum_cls]


def _utcnow() -> datetime:
    return datetime.now(UTC)


class User(Base):
    __tablename__ = "users"

    id: Mapped[uuid.UUID] = mapped_column(Uuid, primary_key=True, default=uuid.uuid4)
    username: Mapped[str] = mapped_column(
        String(50), unique=True, index=True, nullable=False
    )
    email: Mapped[str] = mapped_column(
        String(100), unique=True, index=True, nullable=False
    )
    phone: Mapped[str] = mapped_column(String(20), nullable=False, default="")
    password_hash: Mapped[str] = mapped_column(String(200), nullable=False)
    role: Mapped[UserRole] = mapped_column(
        SAEnum(UserRole, values_callable=_enum_values),
        default=UserRole.USER,
        nullable=False,
    )
    image_file: Mapped[str | None] = mapped_column(String(200), nullable=True)
    is_active: Mapped[bool] = mapped_column(
        Boolean, nullable=False, default=True, server_default="1"
    )
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), nullable=False, default=_utcnow
    )

    messages: Mapped[list["Message"]] = relationship(
        "Message", back_populates="user", cascade="all, delete-orphan"
    )
    subscribers: Mapped[list["Subscriber"]] = relationship(
        "Subscriber", back_populates="user", cascade="all, delete-orphan"
    )

    @property
    def first_name(self) -> str:
        return self.username.split()[0]

    @property
    def is_admin(self) -> bool:
        return self.role == UserRole.ADMIN

    def __repr__(self) -> str:
        return f"User(email={self.email!r}, role={self.role.value!r})"


class Message(Base):
    __tablename__ = "messages"

    id: Mapped[uuid.UUID] = mapped_column(Uuid, primary_key=True, default=uuid.uuid4)
    user_id: Mapped[uuid.UUID | None] = mapped_column(
        Uuid,
        ForeignKey("users.id", ondelete="SET NULL"),
        nullable=True,
        index=True,
    )

    guest_name: Mapped[str | None] = mapped_column(String(80), nullable=True)
    guest_email: Mapped[str | None] = mapped_column(String(160), nullable=True)
    guest_phone: Mapped[str | None] = mapped_column(String(30), nullable=True)
    subject_category: Mapped[str] = mapped_column(
        String(50), nullable=False, default="general"
    )
    message: Mapped[str] = mapped_column(Text, nullable=False)
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), nullable=False, default=_utcnow
    )

    user: Mapped[Optional["User"]] = relationship("User", back_populates="messages")

    def __repr__(self) -> str:
        return f"Message(category={self.subject_category!r})"


class Subscriber(Base):
    __tablename__ = "subscribers"

    id: Mapped[uuid.UUID] = mapped_column(Uuid, primary_key=True, default=uuid.uuid4)
    user_id: Mapped[uuid.UUID | None] = mapped_column(
        Uuid,
        ForeignKey("users.id", ondelete="CASCADE"),
        nullable=True,
        unique=True,
        index=True,
    )
    email: Mapped[str] = mapped_column(
        String(160), unique=True, nullable=False, index=True
    )
    is_active: Mapped[bool] = mapped_column(
        Boolean, nullable=False, default=True, server_default="1"
    )
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), nullable=False, default=_utcnow
    )

    user: Mapped[Optional["User"]] = relationship("User", back_populates="subscribers")

    def __repr__(self) -> str:
        return f"Subscriber(email={self.email!r}, active={self.is_active!r})"
