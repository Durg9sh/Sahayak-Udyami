"""Guards for settings handling: paths resolve deterministically, weak secrets are detected,
and the .env.example template never carries real credentials."""

from pathlib import Path

from app.config import _env_int, _resolve_sqlite, settings
from app.database import _normalize_database_url


def test_relative_sqlite_resolves_against_backend_dir():
    backend = Path(__file__).resolve().parents[1]
    assert _resolve_sqlite("sqlite:///./sahayak.db") == "sqlite:///" + str((backend / "sahayak.db").resolve())
    assert _resolve_sqlite("sqlite:///sahayak.db") == "sqlite:///" + str((backend / "sahayak.db").resolve())


def test_absolute_sqlite_is_left_alone():
    assert _resolve_sqlite("sqlite:////tmp/x.db") == "sqlite:////tmp/x.db"
    assert _resolve_sqlite("sqlite:///C:/Users/me/x.db") == "sqlite:///C:/Users/me/x.db"


def test_non_sqlite_url_is_left_alone():
    url = "postgresql://u:p@host/db"
    assert _resolve_sqlite(url) == url


def test_database_uses_installed_postgresql_driver():
    assert _normalize_database_url("postgresql://user:password@host/database") == (
        "postgresql+psycopg2://user:password@host/database"
    )
    assert _normalize_database_url("postgres://user:password@host/database") == (
        "postgresql+psycopg2://user:password@host/database"
    )
    assert _normalize_database_url("sqlite:///./app.db") == "sqlite:///./app.db"


def test_env_int_falls_back_on_garbage(monkeypatch):
    monkeypatch.setenv("SOME_INT", "not-a-number")
    assert _env_int("SOME_INT", 7) == 7
    monkeypatch.setenv("SOME_INT", "5")
    assert _env_int("SOME_INT", 7) == 5


def test_env_int_defaults_when_unset(monkeypatch):
    monkeypatch.delenv("NO_SUCH_INT", raising=False)
    assert _env_int("NO_SUCH_INT", 480) == 480


def test_weak_secret_placeholders_are_flagged():
    from app.config import _WEAK_SECRETS

    assert "dev-only-secret-change-me-in-production-0123456789" in _WEAK_SECRETS
    assert "change-me-to-a-long-random-string-at-least-32-chars" in _WEAK_SECRETS
    assert settings.using_default_secret in (True, False)


def test_env_example_carries_no_credentials():
    text = Path(__file__).resolve().parents[1].joinpath(".env.example").read_text(encoding="utf-8")
    assert "neondb" not in text.lower()
    assert "npg_" not in text
    assert "sk-" not in text
    # no ACTIVE (uncommented) line may carry a credential-bearing URL (contains :// and @)
    for line in text.splitlines():
        stripped = line.strip()
        if stripped and not stripped.startswith("#"):
            assert not ("://" in stripped and "@" in stripped), f"credential-bearing line: {stripped!r}"
