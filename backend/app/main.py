import logging
from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from sqlalchemy import text

from .config import settings
from .database import Base, SessionLocal, engine
from .routers import admin, auth, match
from .seed import seed

logging.basicConfig(level=logging.INFO, format="%(levelname)s [%(name)s] %(message)s")
log = logging.getLogger("sahayak")


@asynccontextmanager
async def lifespan(app: FastAPI):
    if settings.ENVIRONMENT == "production":
        if settings.using_default_secret:
            raise RuntimeError("SECRET_KEY must be set to a strong random value in production")
        if settings.ADMIN_PASSWORD in {"", "Admin@12345", "admin", "password"}:
            raise RuntimeError("ADMIN_PASSWORD must be changed before starting in production")
    if settings.using_default_secret:
        log.warning(
            "SECRET_KEY is weak or left at its default. Set a long random SECRET_KEY in .env "
            "before exposing this app to the network (see .env.example)."
        )
    if settings.ANTHROPIC_API_KEY:
        log.info("LLM profile extraction enabled (%s)", settings.LLM_MODEL)
    else:
        log.info("LLM profile extraction disabled — using the built-in keyword parser")
    Base.metadata.create_all(bind=engine)
    with SessionLocal() as db:
        seed(db)
    yield


def create_app() -> FastAPI:
    app = FastAPI(
        title="Sahayak-Udyami API",
        description="AI-driven government scheme matching for marginalized entrepreneurs.",
        version="1.1.0",
        lifespan=lifespan,
    )

    app.add_middleware(
        CORSMiddleware,
        allow_origins=settings.CORS_ORIGINS,
        allow_credentials=True,
        allow_methods=["*"],
        allow_headers=["*"],
    )

    app.include_router(auth.router)
    app.include_router(match.router)
    app.include_router(admin.router)

    @app.get("/api/health")
    def health():
        try:
            with SessionLocal() as db:
                db.execute(text("SELECT 1"))
            db_ok = True
        except Exception:  # noqa: BLE001 - report, don't crash the health check
            db_ok = False
        payload = {"status": "ok" if db_ok else "degraded", "database": "ok" if db_ok else "unreachable"}
        return JSONResponse(payload, status_code=200 if db_ok else 503)

    return app


app = create_app()
