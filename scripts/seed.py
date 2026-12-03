"""
Seed the database with demo accounts.

Usage:
    python -m scripts.seed                   # Seed both accounts
    python -m scripts.seed --user            # Seed normal user
    python -m scripts.seed --admin           # Seed admin user
    python -m scripts.seed --reset           # Delete both demo accounts
"""

from __future__ import annotations

import argparse
import asyncio
from dataclasses import dataclass

from sqlalchemy import delete, select

from src.database.config import AsyncSessionLocal, init_db
from src.database.models import User
from src.schemas.users import UserRole
from src.utils.passwords import hash_password


@dataclass(frozen=True)
class DemoAccount:
    """Configuration for a demo account."""

    username: str
    email: str
    phone: str
    password: str
    role: UserRole = UserRole.USER


ACCOUNTS = {
    "user": DemoAccount(
        username="Demo",
        email="demo@mimifua.app",
        phone="0712345678",
        password="demo1234",
    ),
    "admin": DemoAccount(
        username="Admin",
        email="admin@mimifua.app",
        phone="0712345678",
        password="admin1234",
        role=UserRole.ADMIN,
    ),
}


def parse_args() -> argparse.Namespace:
    """Parse command-line arguments."""
    parser = argparse.ArgumentParser(
        description="Seed or reset demo database accounts.",
        formatter_class=argparse.ArgumentDefaultsHelpFormatter,
    )

    selection = parser.add_mutually_exclusive_group()

    selection.add_argument(
        "--user",
        action="store_true",
        help="Target the normal demo user only.",
    )
    selection.add_argument(
        "--admin",
        action="store_true",
        help="Target the demo admin only.",
    )

    parser.add_argument(
        "--reset",
        action="store_true",
        help="Delete the selected demo accounts instead of creating them.",
    )

    return parser.parse_args()


def get_accounts(args: argparse.Namespace) -> list[DemoAccount]:
    """Return the accounts selected by the command-line arguments."""
    if args.user:
        return [ACCOUNTS["user"]]

    if args.admin:
        return [ACCOUNTS["admin"]]

    return list(ACCOUNTS.values())


async def seed_accounts(accounts: list[DemoAccount]) -> None:
    """Create demo accounts that do not already exist."""
    await init_db()

    async with AsyncSessionLocal() as db:
        created = []

        for account in accounts:
            existing = await db.scalar(select(User).where(User.email == account.email))

            if existing is not None:
                print(f"Skipped existing account: {account.email}")
                continue

            user = User(
                username=account.username,
                email=account.email,
                phone=account.phone,
                password_hash=hash_password(account.password),
                role=account.role,
            )

            db.add(user)
            created.append(account.email)

        await db.commit()

        for email in created:
            print(f"Created demo account: {email}")

        if not created:
            print("No accounts needed seeding.")


async def reset_accounts(accounts: list[DemoAccount]) -> None:
    """Delete the selected demo accounts."""
    async with AsyncSessionLocal() as db:
        emails = [account.email for account in accounts]

        result = await db.execute(delete(User).where(User.email.in_(emails)))

        await db.commit()

        print(f"Deleted {result.rowcount or 0} demo account(s).")


async def main() -> None:
    """Run the requested database operation."""
    args = parse_args()

    if args.reset:
        await reset_accounts(list(ACCOUNTS.values()))
    else:
        await seed_accounts(get_accounts(args))


if __name__ == "__main__":
    asyncio.run(main())
