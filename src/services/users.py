"""
User and enquiry services.

Routes stay thin: they validate form input, then call these functions with an
open ``AsyncSession``. That keeps the database work testable without going
through HTTP.
"""

from __future__ import annotations

import uuid

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from src.database.models import Message, Subscriber, User
from src.schemas.users import UserRole


async def get_user_by_email(db: AsyncSession, email: str) -> User | None:
    return await db.scalar(select(User).where(User.email == email.lower()))


async def get_user_by_username(db: AsyncSession, username: str) -> User | None:
    return await db.scalar(select(User).where(User.username == username))


async def get_user_by_id(db: AsyncSession, user_id: uuid.UUID) -> User | None:
    return await db.get(User, user_id)


async def create_user(
    db: AsyncSession,
    *,
    username: str,
    email: str,
    phone: str,
    password_hash: str,
    role: UserRole = UserRole.USER,
) -> User:
    user = User(
        username=username,
        email=email.lower(),
        phone=phone,
        password_hash=password_hash,
        role=role,
    )
    db.add(user)
    await db.commit()
    await db.refresh(user)
    return user


async def unique_username(db: AsyncSession, base: str) -> str:
    """Return ``base`` or the first free ``base-2``, ``base-3`` variant."""

    candidate = base.strip()[:50] or "guest"
    suffix = 2

    while await get_user_by_username(db, candidate):
        tail = f"-{suffix}"
        candidate = f"{base[: 50 - len(tail)]}{tail}"
        suffix += 1

    return candidate


async def list_users(db: AsyncSession) -> list[User]:
    result = await db.scalars(select(User).order_by(User.created_at.desc()))
    return list(result)


async def save_message(
    db: AsyncSession,
    *,
    name: str,
    email: str,
    phone: str,
    service: str,
    message: str,
    user_id: uuid.UUID | None = None,
) -> Message:
    enquiry = Message(
        user_id=user_id,
        guest_name=name,
        guest_email=email,
        guest_phone=phone or None,
        subject_category=service,
        message=message,
    )
    db.add(enquiry)
    await db.commit()
    await db.refresh(enquiry)
    return enquiry


async def add_subscriber(
    db: AsyncSession,
    email: str,
    *,
    user_id: uuid.UUID | None = None,
) -> Subscriber:
    email = email.lower()
    subscriber = await db.scalar(select(Subscriber).where(Subscriber.email == email))

    if subscriber is None:
        subscriber = Subscriber(email=email, user_id=user_id)
        db.add(subscriber)
    else:
        subscriber.is_active = True
        if user_id and subscriber.user_id is None:
            subscriber.user_id = user_id

    await db.commit()
    await db.refresh(subscriber)
    return subscriber
