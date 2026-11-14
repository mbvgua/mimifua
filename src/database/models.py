"""
this defines the tables to be used within our application using SQLAlchemy ORM.
opted for this and not raw sql as I do not have any advanced SQL
features(views, stored procedures, triggers) that I need at the moment, hence
this works just fine.

Includes:
    * users         - authentication and RBAC
    * messages      -
    * subscribers   -
"""

from __future__ import annotations

from datetime import datetime, UTC, date
from typing import List, Optional

from sqlalchemy import Boolean, DateTime, Enum, ForeignKey, String, Text, Uuid
from sqlalchemy.orm import Mapped, mapped_column, relationship

from src.config import get_settings
from src.database.config import Base
from src.schemas.users import UserRole

import uuid

settings = get_settings()


def _enum_values(enum_cls: type[Enum]) -> list[str]:
    """
    tell SQLAlchemy's Enum column to persist the enum's *values* ("user",
    "attendant", "admin") rather than its member names ("ADMIN", "FEED").

    without this the database ends up full of SCREAMING_SNAKE_CASE and any raw
    SQL, migration or report written against the table would have to know that
    quirk.
    """

    return [member.value for member in enum_cls]


def _utcnow() -> datetime:
    return datetime.now(UTC)


class User(Base):
    __tablename__ = "users"

    id: Mapped[uuid.UUID] = mapped_column(Uuid, primary_key=True, default=uuid.uuid4)
    username: Mapped[str] = mapped_column(
        String(50),
        unique=True,
        index=True,
        nullable=False,
    )
    email: Mapped[str] = mapped_column(
        String(100),
        unique=True,
        index=True,
        nullable=False,
    )
    phone: Mapped[str] = mapped_column(String(20), nullable=False)
    password_hash: Mapped[str] = mapped_column(String(200), nullable=False)
    role: Mapped[UserRole] = mapped_column(
        Enum(UserRole, values_callable=_enum_values),
        default=UserRole.USER,
        nullable=False,
    )
    image_file: Mapped[str | None] = mapped_column(
        String(200),
        nullable=True,
        default=None,
    )
    is_active: Mapped[bool] = mapped_column(
        Boolean,
        nullable=False,
        default=True,
        server_default="1",
    )
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        default=_utcnow(),
    )

    # relationships
    messages: Mapped[List["Messages"]] = relationship(
        "Messages", back_populates="user", cascade="all, delete-orphan"
    )

    @property
    def image_path(self) -> str:
        """
        decorator ensure that if a user fails to upload their image, it
        redirects to the set default profile image, otherwise It displays the
        image straight from out s3 bucket
        """
        if self.image_file:
            # return get_image_url(self.image_file, "profiles")
            return f"{settings.media_dir}/{self.image_file}"

        return f"{settings.static_dir}/images/profiles/default-profile.webp"

    @property
    def is_admin(self) -> bool:
        return self.role == UserRole.ADMIN

    def __repr__(self) -> str:
        return f"User(id={self.id!r}, name={self.username!r})"


class Message(Base):
    __tablename__ = "messages"

    id: Mapped[uuid.UUID] = mapped_column(Uuid, primary_key=True, default=uuid.uuid4)
    # Optional Foreign Key: Allows logged-in users to link messages,
    # while still supporting anonymous/guest contact form submissions if needed.
    user_id: Mapped[uuid.UUID | None] = mapped_column(
        Uuid,
        ForeignKey("users.id", ondelete="SET NULL"),
        nullable=True,
        index=True,
    )

    # Fallback/Guest contact fields (used if user_id is null)
    guest_name: Mapped[str | None] = mapped_column(String(50), nullable=True)
    guest_email: Mapped[str | None] = mapped_column(String(100), nullable=True)
    guest_phone: Mapped[str | None] = mapped_column(String(20), nullable=True)

    subject_category: Mapped[str] = mapped_column(
        String(50), nullable=False, default="general"
    )
    message: Mapped[str] = mapped_column(
        Text,
        nullable=False,
    )
    # service: Mapped[UserRole] = mapped_column(
    #     Enum(UserRole, values_callable=_enum_values),
    #     default=UserRole.USER,
    #     nullable=False,
    # )
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        default=_utcnow(),
    )

    # relationship back to Users
    user: Mapped[Optional["Users"]] = relationship("Users", back_populates="messages")

    def __repr__(self) -> str:
        return f"Message(id={self.id!r}, category={self.subject_category!r})"


class Subscriber(Base):
    __tablename__ = "subscribers"

    id: Mapped[uuid.UUID] = mapped_column(Uuid, primary_key=True, default=uuid.uuid4)

    # Link subscriber directly to a user account if they are registered
    user_id: Mapped[uuid.UUID | None] = mapped_column(
        Uuid,
        ForeignKey("users.id", ondelete="CASCADE"),
        nullable=True,
        unique=True,
        index=True,
    )

    email: Mapped[str] = mapped_column(
        String(100), unique=True, nullable=False, index=True
    )
    is_active: Mapped[bool] = mapped_column(
        Boolean,
        nullable=False,
        default=True,
        server_default="1",
    )
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        default=_utcnow,
    )

    # Relationship back to Users
    user: Mapped[Optional["Users"]] = relationship(
        "Users", back_populates="subscriber_profile"
    )

    def __repr__(self) -> str:
        return f"Subscriber(email={self.email!r}, active={self.is_active!r})"
