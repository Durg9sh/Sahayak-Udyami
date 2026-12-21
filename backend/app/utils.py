from datetime import date, datetime, timezone
from typing import Optional

from .config import settings


def utcnow() -> datetime:
    return datetime.now(timezone.utc)


def verification_state(last_verified: Optional[date]) -> str:
    """'verified' | 'stale' | 'unverified' - used to show how trustworthy a scheme record is."""
    if last_verified is None:
        return "unverified"
    age_days = (date.today() - last_verified).days
    return "stale" if age_days > settings.STALE_DAYS else "verified"
