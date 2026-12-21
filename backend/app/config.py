import os
from pathlib import Path

try:
    from dotenv import load_dotenv

    load_dotenv(Path(__file__).resolve().parent.parent / ".env")
except ImportError:  # python-dotenv is only needed when a .env file is used
    pass

_BACKEND_DIR = Path(__file__).resolve().parent.parent
_DEFAULT_SECRET = "dev-only-secret-change-me-in-production-0123456789"
_WEAK_SECRETS = {
    _DEFAULT_SECRET,
    "change-me-to-a-long-random-string-at-least-32-chars",
    "secret",
    "changeme",
    "change-me",
}


def _resolve_sqlite(url: str) -> str:
    """Resolve a relative SQLite path against the backend folder, so the app finds the same
    database no matter which directory the server was started from."""
    if not url.startswith("sqlite:///"):
        return url
    rel = url[len("sqlite:///"):]
    if rel.startswith("/") or rel[:2] in ("C:", "D:", "E:", "F:"):
        return url  # already absolute (posix/windows)
    return "sqlite:///" + str((_BACKEND_DIR / rel).resolve())


def _env_int(name: str, default: int) -> int:
    try:
        return int(os.getenv(name, "") or "")
    except ValueError:
        return default


class Settings:
    DATABASE_URL: str = _resolve_sqlite(os.getenv("DATABASE_URL", "sqlite:///./sahayak.db"))
    SECRET_KEY: str = os.getenv("SECRET_KEY", _DEFAULT_SECRET)
    ACCESS_TOKEN_MINUTES: int = _env_int("ACCESS_TOKEN_MINUTES", 480)
    ENVIRONMENT: str = os.getenv("ENVIRONMENT", "development").strip().lower()

    ADMIN_NAME: str = os.getenv("ADMIN_NAME", "Admin")
    ADMIN_EMAIL: str = os.getenv("ADMIN_EMAIL", "admin@sahayak.in").lower()
    ADMIN_PASSWORD: str = os.getenv("ADMIN_PASSWORD", "Admin@12345")

    ANTHROPIC_API_KEY: str = os.getenv("ANTHROPIC_API_KEY", "")
    LLM_MODEL: str = os.getenv("LLM_MODEL", "claude-sonnet-5-5")

    CORS_ORIGINS: list[str] = [
        o.strip() for o in os.getenv("CORS_ORIGINS", "http://localhost:5173").split(",") if o.strip()
    ]

    # A scheme not re-verified within this many days is flagged as stale
    STALE_DAYS: int = _env_int("STALE_DAYS", 180)

    @property
    def using_default_secret(self) -> bool:
        return self.SECRET_KEY in _WEAK_SECRETS or len(self.SECRET_KEY) < 32


settings = Settings()
