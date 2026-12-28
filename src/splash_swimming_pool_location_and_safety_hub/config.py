"""Runtime configuration with explicit production safety checks."""
from __future__ import annotations

import os
from dataclasses import dataclass
from pathlib import Path

from dotenv import load_dotenv


@dataclass(frozen=True, slots=True)
class Settings:
    database_path: str = "data/splash.sqlite3"
    environment: str = "development"
    api_key: str | None = None
    verification_ttl_days: int = 180
    max_search_radius_km: float = 200.0
    max_page_size: int = 100

    @classmethod
    def from_env(cls) -> "Settings":
        load_dotenv(override=False)
        settings = cls(
            database_path=os.getenv("SPLASH_DATABASE_PATH", "data/splash.sqlite3"),
            environment=os.getenv("SPLASH_ENV", "development").strip().lower(),
            api_key=os.getenv("SPLASH_API_KEY") or None,
            verification_ttl_days=int(os.getenv("SPLASH_VERIFICATION_TTL_DAYS", "180")),
            max_search_radius_km=float(os.getenv("SPLASH_MAX_SEARCH_RADIUS_KM", "200")),
            max_page_size=int(os.getenv("SPLASH_MAX_PAGE_SIZE", "100")),
        )
        settings.validate()
        return settings

    def validate(self) -> None:
        if not self.database_path.strip():
            raise ValueError("database_path must not be blank")
        if self.environment not in {"development", "test", "staging", "production"}:
            raise ValueError("SPLASH_ENV must be development, test, staging, or production")
        if self.verification_ttl_days < 1:
            raise ValueError("verification_ttl_days must be positive")
        if not 1 <= self.max_page_size <= 500:
            raise ValueError("max_page_size must be between 1 and 500")
        if not 0 < self.max_search_radius_km <= 500:
            raise ValueError("max_search_radius_km must be greater than 0 and at most 500 km")
        if self.api_key is not None and len(self.api_key) < 32:
            raise ValueError("SPLASH_API_KEY must contain at least 32 characters")
        if self.environment == "production" and self.api_key is None:
            raise ValueError("SPLASH_API_KEY is required when SPLASH_ENV=production")
        if self.database_path != ":memory:":
            Path(self.database_path).expanduser().resolve().parent.mkdir(parents=True, exist_ok=True)
