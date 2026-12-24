import os

os.environ["DATABASE_URL"] = "sqlite:///./test-smoke.db"

from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool

from app.database import Base, get_db
from app.main import app
from app.models import Scheme, User
from app.seed import seed
from app.config import settings
from app.security import hash_password


def _test_db():
    engine = create_engine(
        "sqlite://",
        connect_args={"check_same_thread": False},
        poolclass=StaticPool,
    )
    Base.metadata.create_all(bind=engine)
    return engine, sessionmaker(bind=engine, autoflush=False, expire_on_commit=False)


def test_login_match_and_admin_verify_smoke(monkeypatch):
    engine, SessionLocal = _test_db()
    monkeypatch.setattr(settings, "ADMIN_PASSWORD", "SecureAdmin1234")

    with SessionLocal() as db:
        db.add(User(name="Smoke Admin", email="admin@example.com", password_hash=hash_password("Admin1234"), role="admin"))
        db.add(User(name="Smoke User", email="user@example.com", password_hash=hash_password("User1234"), role="user"))
        db.add(
            Scheme(
                code="SMOKE_SCHEME",
                name="Smoke Scheme",
                authority="Test",
                description="Test scheme",
                rules=[{"field": "age", "op": "gte", "value": 18, "label": "Age 18+"}],
                financial={"max_amount": 100000, "indicative": True},
                is_active=True,
                last_verified=None,
                version=1,
            )
        )
        db.commit()

    def override_db():
        with SessionLocal() as db:
            yield db

    app.dependency_overrides[get_db] = override_db
    try:
        with TestClient(app) as client:
            login = client.post(
                "/api/auth/login",
                json={"email": "admin@example.com", "password": "Admin1234"},
            )
            assert login.status_code == 200
            admin_token = login.json()["access_token"]

            user_login = client.post(
                "/api/auth/login",
                json={"email": "user@example.com", "password": "User1234"},
            )
            assert user_login.status_code == 200
            user_token = user_login.json()["access_token"]

            match = client.post(
                "/api/match",
                headers={"Authorization": f"Bearer {user_token}"},
                json={"text": "I am 34 years old and need a loan", "priority": "balanced"},
            )
            assert match.status_code == 200
            assert match.json()["profile"]["age"] == 34

            schemes = client.get(
                "/api/admin/schemes",
                headers={"Authorization": f"Bearer {admin_token}"},
            )
            assert schemes.status_code == 200
            scheme_id = schemes.json()[0]["id"]

            verified = client.post(
                f"/api/admin/schemes/{scheme_id}/verify",
                headers={"Authorization": f"Bearer {admin_token}"},
            )
            assert verified.status_code == 200
            assert verified.json()["verification"] == "verified"
    finally:
        app.dependency_overrides.clear()


def test_seed_removes_legacy_svanidhi_record(monkeypatch):
    engine, SessionLocal = _test_db()
    monkeypatch.setattr(settings, "ADMIN_PASSWORD", "SecureAdmin1234")
    with SessionLocal() as db:
        db.add(
            Scheme(
                code="PM_SVANIDHI",
                name="Legacy PM SVANidhi record",
                is_active=True,
                version=1,
            )
        )
        db.commit()

        seed(db)

        assert db.query(Scheme).filter_by(code="PM_SVANIDHI").first() is None
