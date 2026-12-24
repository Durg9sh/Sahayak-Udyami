import os
import sys
from pathlib import Path

# Add backend/ to sys.path so `app.*` imports resolve
BACKEND_DIR = Path(__file__).resolve().parent.parent / "backend"
if str(BACKEND_DIR) not in sys.path:
    sys.path.insert(0, str(BACKEND_DIR))

# Prefer Neon / Postgres environment variables injected by Vercel
db_url = (
    os.getenv("DATABASE_URL")
    or os.getenv("POSTGRES_URL")
    or os.getenv("DATABASE_URL_UNPOOLED")
)
if db_url:
    os.environ["DATABASE_URL"] = db_url
elif os.getenv("VERCEL"):
    raise RuntimeError(
        "DATABASE_URL is not configured. Connect Neon Postgres to this Vercel project."
    )

from app.main import app  # noqa: E402
