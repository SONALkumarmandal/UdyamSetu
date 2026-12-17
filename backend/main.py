from contextlib import asynccontextmanager
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from flow1_ingestion.upload_circular.routes import router as upload_circular_router
from flow2_eligibility.synthesis_and_stream.routes import router as eligibility_router
from shared.auth.repository import ensure_bootstrap_admin
from shared.auth.routes import router as auth_router
from shared.auth.security import hash_password
from shared.config.groq_client import get_groq_client
from shared.config.settings import settings
from shared.db.neon_pool import close_db_pool, get_db_pool
from shared.db.session import get_db_cursor


@asynccontextmanager
async def lifespan(app: FastAPI):
    if bool(settings.bootstrap_admin_email) != bool(settings.bootstrap_admin_password):
        raise RuntimeError(
            "BOOTSTRAP_ADMIN_EMAIL and BOOTSTRAP_ADMIN_PASSWORD must be set together."
        )

    get_db_pool()
    try:
        if settings.bootstrap_admin_email and settings.bootstrap_admin_password:
            ensure_bootstrap_admin(
                email=str(settings.bootstrap_admin_email).strip().lower(),
                password_hash=hash_password(
                    settings.bootstrap_admin_password.get_secret_value()
                ),
            )
        yield
    finally:
        close_db_pool()


app = FastAPI(title="MSME Circular Matcher API", version="0.1.0", lifespan=lifespan)
app.include_router(auth_router)
app.include_router(upload_circular_router)
app.include_router(eligibility_router)

app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.frontend_origins,
    allow_credentials=True,
    allow_methods=["GET", "POST", "OPTIONS"],
    allow_headers=["Authorization", "Content-Type"],
)


@app.get("/health")
def health():
    client = get_groq_client()
    with get_db_cursor() as cur:
        cur.execute("SELECT 1 AS ok")
        db_row = cur.fetchone()

    return {
        "status": "ok",
        "model": settings.groq_model,
        "groq_client_initialized": client is not None,
        "db_connected": bool(db_row and db_row["ok"] == 1),
        "has_redis_url": bool(settings.redis_url),
    }