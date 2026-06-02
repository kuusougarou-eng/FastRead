from functools import lru_cache
import os
from dataclasses import dataclass
from pathlib import Path


@dataclass(frozen=True)
class Settings:
    database_url: str = "sqlite:///./reading_shower.db"
    clerk_jwks_url: str | None = None
    clerk_issuer: str | None = None
    clerk_secret_key: str | None = None
    stripe_secret_key: str | None = None
    stripe_webhook_secret: str | None = None
    stripe_price_id_pro: str | None = None
    app_url: str = "http://localhost:3000"
    dev_auth_enabled: bool = True
    free_monthly_doc_limit: int = 30
    free_monthly_chars_limit: int = 300000
    free_single_doc_char_limit: int = 10000
    pro_monthly_doc_limit: int = 300
    pro_monthly_chars_limit: int = 3000000
    pro_single_doc_char_limit: int = 100000
    cors_origins: str = "http://localhost:3000,http://127.0.0.1:3000,http://localhost:3001,http://127.0.0.1:3001"

    @property
    def sqlite_path(self) -> str:
        if self.database_url.startswith("sqlite:///"):
            return self.database_url.removeprefix("sqlite:///")
        return "./reading_shower.db"

    @property
    def cors_origin_list(self) -> list[str]:
        return [origin.strip() for origin in self.cors_origins.split(",") if origin.strip()]


@lru_cache
def get_settings() -> Settings:
    _load_env_file(Path(".env"))
    return Settings(
        database_url=os.getenv("DATABASE_URL", "sqlite:///./reading_shower.db"),
        clerk_jwks_url=os.getenv("CLERK_JWKS_URL") or None,
        clerk_issuer=os.getenv("CLERK_ISSUER") or None,
        clerk_secret_key=os.getenv("CLERK_SECRET_KEY") or None,
        stripe_secret_key=os.getenv("STRIPE_SECRET_KEY") or None,
        stripe_webhook_secret=os.getenv("STRIPE_WEBHOOK_SECRET") or None,
        stripe_price_id_pro=os.getenv("STRIPE_PRICE_ID_PRO") or None,
        app_url=os.getenv("NEXT_PUBLIC_APP_URL", "http://localhost:3000"),
        dev_auth_enabled=_get_bool("DEV_AUTH_ENABLED", True),
        free_monthly_doc_limit=_get_int("FREE_MONTHLY_DOC_LIMIT", 30),
        free_monthly_chars_limit=_get_int("FREE_MONTHLY_CHARS_LIMIT", 300000),
        free_single_doc_char_limit=_get_int("FREE_SINGLE_DOC_CHAR_LIMIT", 10000),
        pro_monthly_doc_limit=_get_int("PRO_MONTHLY_DOC_LIMIT", 300),
        pro_monthly_chars_limit=_get_int("PRO_MONTHLY_CHARS_LIMIT", 3000000),
        pro_single_doc_char_limit=_get_int("PRO_SINGLE_DOC_CHAR_LIMIT", 100000),
        cors_origins=os.getenv(
            "CORS_ORIGINS",
            "http://localhost:3000,http://127.0.0.1:3000,http://localhost:3001,http://127.0.0.1:3001",
        ),
    )


def _get_int(name: str, default: int) -> int:
    raw = os.getenv(name)
    if raw is None:
        return default
    return int(raw)


def _get_bool(name: str, default: bool) -> bool:
    raw = os.getenv(name)
    if raw is None:
        return default
    return raw.lower() in {"1", "true", "yes", "on"}


def _load_env_file(path: Path) -> None:
    if not path.exists():
        return
    for line in path.read_text(encoding="utf-8").splitlines():
        stripped = line.strip()
        if not stripped or stripped.startswith("#") or "=" not in stripped:
            continue
        key, value = stripped.split("=", 1)
        key = key.strip()
        value = value.strip().strip('"').strip("'")
        os.environ.setdefault(key, value)
