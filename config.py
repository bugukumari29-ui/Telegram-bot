"""Loads settings from environment variables."""
import os
from dataclasses import dataclass, field

from dotenv import load_dotenv

load_dotenv()


@dataclass(frozen=True)
class Settings:
    token: str = os.getenv("BOT_TOKEN", "")
    admin_ids: frozenset = field(
        default_factory=lambda: frozenset(
            int(x) for x in os.getenv("ADMIN_IDS", "").split(",") if x.strip().isdigit()
        )
    )
    webhook_url: str = os.getenv("WEBHOOK_URL", "").rstrip("/")
    webhook_secret: str = os.getenv("WEBHOOK_SECRET", "")
    port: int = int(os.getenv("PORT", "8080"))


settings = Settings()

if not settings.token:
    raise RuntimeError("BOT_TOKEN is not set. Check your .env file or hosting environment variables.")
