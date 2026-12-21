"""Initial data: first admin account + starter scheme knowledge base.

IMPORTANT: the scheme figures below are INDICATIVE starter data compiled for the prototype.
They are intentionally stored as "unverified" (last_verified = null). A real admin must compare each
record with the official source (see `source_url`) and click "Mark verified" in the admin dashboard.
That is the "verified and versioned data" strategy from the project PPT.

Run manually:  python -m app.seed          (adds missing data)
"""

from sqlalchemy import delete, select
from sqlalchemy.orm import Session

from .config import settings
from .database import Base, SessionLocal, engine
from .models import Scheme, User
from .seed_data import SCHEMES
from .security import hash_password


def seed(db: Session) -> None:
    db.execute(delete(Scheme).where(Scheme.code == "PM_SVANIDHI"))
    if not db.scalars(select(User).where(User.role == "admin")).first():
        db.add(
            User(
                name=settings.ADMIN_NAME,
                email=settings.ADMIN_EMAIL,
                password_hash=hash_password(settings.ADMIN_PASSWORD),
                role="admin",
            )
        )
    existing = set(db.scalars(select(Scheme.code)).all())
    for s in SCHEMES:
        if s["code"] not in existing:
            is_active = s["code"] != "STAND_UP_INDIA"
            db.add(Scheme(**s, version=1, last_verified=None, is_active=is_active))
    stand_up = db.scalars(select(Scheme).where(Scheme.code == "STAND_UP_INDIA")).first()
    if stand_up is not None:
        stand_up.is_active = False
    db.commit()


if __name__ == "__main__":
    Base.metadata.create_all(bind=engine)
    with SessionLocal() as session:
        seed(session)
    print("Database ready. Admin:", settings.ADMIN_EMAIL)
