import os
import sys
from pathlib import Path

# Add backend/ to sys.path so `app.*` imports resolve
BACKEND_DIR = Path(__file__).resolve().parent.parent / "backend"
if str(BACKEND_DIR) not in sys.path:
    sys.path.insert(0, str(BACKEND_DIR))

# Use writable /tmp on Vercel serverless functions if no external DATABASE_URL is set
os.environ.setdefault("DATABASE_URL", "sqlite:////tmp/sahayak.db")

from app.main import app  # noqa: E402
