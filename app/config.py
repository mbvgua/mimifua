"""Application settings loaded from the environment."""

from __future__ import annotations

import os
from pathlib import Path

from dotenv import load_dotenv

BASE_DIR = Path(__file__).resolve().parent
ROOT_DIR = BASE_DIR.parent

load_dotenv(ROOT_DIR / ".env")


class Settings:
    app_name: str = os.getenv("APP_NAME", "MimiFua")
    environment: str = os.getenv("ENVIRONMENT", "development")
    secret_key: str = os.getenv("SECRET_KEY", "dev-only-change-me")
    secure_cookies: bool = os.getenv("SECURE_COOKIES", "false").lower() == "true"
    session_cookie: str = "mimifua_session"
    session_max_age: int = 60 * 60 * 24 * 14
    database_path: Path = Path(
        os.getenv("DATABASE_PATH", str(ROOT_DIR / "mimifua.db"))
    )
    default_description: str = (
        "MimiFua is Nairobi's friendliest laundry and dry-cleaning studio. "
        "Free pickup, careful cleaning, and crisp delivery in 24 hours."
    )

    @property
    def is_production(self) -> bool:
        return self.environment.lower() == "production"


settings = Settings()
