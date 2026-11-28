from __future__ import annotations

import os
from dataclasses import dataclass


def _int(source: dict[str, str], name: str, default: int, minimum: int = 1) -> int:
    raw = source.get(name, str(default))
    try:
        value = int(raw)
    except ValueError as exc:
        raise ValueError(f"{name} must be an integer") from exc
    if value < minimum:
        raise ValueError(f"{name} must be at least {minimum}")
    return value


@dataclass(frozen=True, slots=True)
class Settings:
    environment: str = "development"
    database_path: str = "data/whatsapp_agent.db"
    api_key: str | None = None
    meta_app_secret: str | None = None
    meta_verify_token: str | None = None
    max_request_bytes: int = 65_536
    rate_limit_per_minute: int = 60
    handoff_keywords: tuple[str, ...] = (
        "human",
        "agent",
        "representative",
        "complaint",
        "urgent",
    )
    business_name: str = "Optimus Demo Clinic"

    @property
    def is_production(self) -> bool:
        return self.environment == "production"


def load_settings(environ: dict[str, str] | None = None) -> Settings:
    source = dict(os.environ if environ is None else environ)
    environment = source.get("ENVIRONMENT", "development").strip().lower()
    if environment not in {"development", "test", "production"}:
        raise ValueError("ENVIRONMENT must be development, test, or production")
    api_key = source.get("API_KEY") or None
    app_secret = source.get("META_APP_SECRET") or None
    verify_token = source.get("META_VERIFY_TOKEN") or None
    if environment == "production":
        for name, value in {
            "API_KEY": api_key,
            "META_APP_SECRET": app_secret,
            "META_VERIFY_TOKEN": verify_token,
        }.items():
            if value is None or len(value) < 32:
                raise ValueError(f"{name} must contain at least 32 characters in production")
    return Settings(
        environment=environment,
        database_path=source.get("DATABASE_PATH", "data/whatsapp_agent.db"),
        api_key=api_key,
        meta_app_secret=app_secret,
        meta_verify_token=verify_token,
        max_request_bytes=_int(source, "MAX_REQUEST_BYTES", 65_536, 1_024),
        rate_limit_per_minute=_int(source, "RATE_LIMIT_PER_MINUTE", 60),
        business_name=source.get("BUSINESS_NAME", "Optimus Demo Clinic").strip() or "Optimus Demo Clinic",
    )
