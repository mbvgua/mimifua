"""
Application settings loaded from the environment.

defines the main settings to be used within the application. we utilize
"pydantic_settings" and not the classic "python_dotenv" module as it provides
better type hinting among other things.

the settings object is deliberately free of any filesystem side effects so that
tests can point DATABASE_URL at a throwaway database before anything is imported.
"""

from __future__ import annotations
from functools import lru_cache

import os
from pathlib import Path

from pydantic import SecretStr
from pydantic_settings import BaseSettings, SettingsConfigDict

BASE_DIR = Path(__file__).resolve().parent


class Settings(BaseSettings):
    """
    contains applications environmental variables and sensitive information,
    usually loaded from a ".env" file.
    """

    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        case_sensitive=False,
        extra="ignore",
    )

    # --- database
    database_url: str

    # --- session handling
    secret_key: SecretStr
    session_cookie: str = "mimifua_session"
    session_max_age: int = 60 * 60 * 5  # 5hr sessions
    secure_https_cookies_only: bool  # set true in prod behind HTTPS, false in local dev

    # --- app misc
    app_name: str
    environment: str
    default_description: str = (
        "MimiFua is Nairobi's friendliest laundry and dry-cleaning studio. "
        "Free pickup, careful cleaning, and crisp delivery in 24 hours."
    )
    static_dir: Path = BASE_DIR / "static"
    templates_dir: Path = BASE_DIR / "templates"
    media_dir: Path = BASE_DIR.parent / "media"

    @property
    def is_production(self) -> bool:
        return self.environment.lower() == "production"

    @property
    def is_sqlite(self) -> bool:
        """whether we are talking to sqlite, which needs a few special cases."""
        return self.database_url.startswith("sqlite")


@lru_cache
def get_settings() -> Settings:
    """
    "lru_cache" helps ensure only one instance is defined throughout the
    applications lifespan and not a new instance with each initialization.
    """
    return Settings()
