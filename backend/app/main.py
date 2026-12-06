from contextlib import asynccontextmanager
from pathlib import Path
from collections import defaultdict, deque
from threading import Lock
from time import monotonic
import secrets
import re
import logging

from fastapi import FastAPI, Request
from fastapi.middleware.cors import CORSMiddleware
from starlette.middleware.trustedhost import TrustedHostMiddleware
from sqlalchemy import inspect, text

from app.core.config import settings, validate_runtime_settings
from app.db.database import Base, engine, SessionLocal
from app.api.routes import router
from app.services.catalogue import seed_catalogue
from app.db.models import User
from app.services.knowledge import seed_knowledge
from app.core.security import hash_password


@asynccontextmanager
async def lifespan(application: FastAPI):
    validate_runtime_settings()
    global _redis
    if settings.redis_url:
        try:
            from redis.asyncio import Redis
            _redis = Redis.from_url(settings.redis_url, encoding="utf-8", decode_responses=True, socket_connect_timeout=3, socket_timeout=3)
            await _redis.ping()
        except Exception as exc:
            logger.exception("Shared rate limiter connection failed")
            raise RuntimeError("Redis is required and must be reachable before the API starts") from exc
    elif settings.environment.lower() == "production":
        raise RuntimeError("Production requires Redis-backed shared rate limiting")
    if settings.auto_create_schema:
        Base.metadata.create_all(bind=engine)
        # Narrow compatibility additions for pre-migration local demo databases.
        # Staging/production schema evolution is exclusively Alembic-managed.
        inspector = inspect(engine)
        if "users" in inspector.get_table_names():
            columns = {column["name"] for column in inspector.get_columns("users")}
            if "token_version" not in columns:
                with engine.begin() as connection:
                    connection.execute(text("ALTER TABLE users ADD COLUMN token_version INTEGER NOT NULL DEFAULT 0"))
        inspector = inspect(engine)
        if "purchase_orders" in inspector.get_table_names():
            columns = {column["name"] for column in inspector.get_columns("purchase_orders")}
            if "ordered_quantity" not in columns:
                with engine.begin() as connection:
                    connection.execute(text("ALTER TABLE purchase_orders ADD COLUMN ordered_quantity FLOAT NOT NULL DEFAULT 1.0"))
        inspector = inspect(engine)
        if "parent_student_links" in inspector.get_table_names():
            columns = {column["name"] for column in inspector.get_columns("parent_student_links")}
            with engine.begin() as connection:
                for column in ("parent_consented_at", "student_consented_at"):
                    if column not in columns:
                        connection.execute(text(f"ALTER TABLE parent_student_links ADD COLUMN {column} TIMESTAMP NULL"))
    # Migration-managed deployments set AUTO_CREATE_SCHEMA=false and run Alembic first.
    Path(settings.upload_dir).mkdir(parents=True, exist_ok=True)
    db = SessionLocal()
    try:
        seed_catalogue(db)
        seed_knowledge(db)
        if settings.bootstrap_admin_email and settings.bootstrap_admin_password:
            email = settings.bootstrap_admin_email.strip().lower()
            existing = db.query(User).filter_by(email=email).first()
            if not existing:
                db.add(User(email=email, password_hash=hash_password(settings.bootstrap_admin_password), full_name=settings.bootstrap_admin_name, role="admin"))
                db.commit()
    finally:
        db.close()
    yield
    if _redis is not None:
        await _redis.aclose()


app = FastAPI(
    title=settings.app_name,
    version="public-demo-1.0.0",
    description=(
        "Public demonstration edition of the Arya University institutional academic platform. "
        "Programme and fee records are illustrative and require institutional verification."
    ),
    lifespan=lifespan,
)

# Lightweight single-process login abuse guard. For multi-worker/production deployments,
# place a shared Redis/API-gateway rate limiter in front of the application.
_login_attempts = defaultdict(deque)
_ai_attempts = defaultdict(deque)
_login_lock = Lock()
_redis = None
logger = logging.getLogger("arya_university.security")

async def _shared_rate_limit(key: str, limit: int, window: int) -> tuple[bool, int]:
    """Redis-backed fixed-window limiter; local fallback is development-only."""
    global _redis
    if _redis is not None:
        script = "local n=redis.call('INCR',KEYS[1]); if n==1 then redis.call('EXPIRE',KEYS[1],ARGV[1]); end; local ttl=redis.call('TTL',KEYS[1]); return {n,ttl}"
        count, ttl = await _redis.eval(script, 1, key, window)
        return int(count) <= limit, max(1, int(ttl))
    if settings.environment.lower() == "production":
        raise RuntimeError("Shared rate limiter unavailable")
    now = monotonic()
    store = _login_attempts if key.startswith("login:") else _ai_attempts
    with _login_lock:
        if len(store) > 5000:
            for address in list(store.keys()):
                history = store[address]
                while history and now - history[0] > window:
                    history.popleft()
                if not history:
                    store.pop(address, None)
        bucket = store[key.split(":", 1)[-1]]
        while bucket and now - bucket[0] > window:
            bucket.popleft()
        if len(bucket) >= limit:
            return False, max(1, int(window - (now - bucket[0])))
        bucket.append(now)
        return True, window

@app.middleware("http")
async def institutional_security_middleware(request: Request, call_next):
    client = request.client.host if request.client else "unknown"
    path = request.url.path
    if (path.endswith("/auth/login") or "/auth/mfa/" in path) and request.method == "POST":
        allowed, retry = await _shared_rate_limit(f"login:{client}", settings.login_rate_limit_attempts, settings.login_rate_limit_window_seconds)
        if not allowed:
            from fastapi.responses import JSONResponse
            return JSONResponse(status_code=429, content={"detail": "Too many login attempts. Try again later."}, headers={"Retry-After": str(retry)})
    if path.endswith(("/assistant/chat", "/institutional/ai/semantic-retrieve", "/discovery/recommendations")):
        allowed, retry = await _shared_rate_limit(f"ai:{client}", 30, 60)
        if not allowed:
            from fastapi.responses import JSONResponse
            return JSONResponse(status_code=429, content={"detail": "AI request limit reached. Try again shortly."}, headers={"Retry-After": str(retry)})
    response = await call_next(request)
    if settings.security_headers_enabled:
        response.headers["X-Content-Type-Options"] = "nosniff"
        response.headers["X-Frame-Options"] = "DENY"
        response.headers["Referrer-Policy"] = "strict-origin-when-cross-origin"
        response.headers["Permissions-Policy"] = "camera=(), microphone=(), geolocation=()"
        response.headers["Cross-Origin-Opener-Policy"] = "same-origin"
        response.headers["Cross-Origin-Resource-Policy"] = "same-site"
        if path.startswith(settings.api_prefix):
            response.headers["Cache-Control"] = "no-store"
        supplied_request_id = request.headers.get("X-Request-ID", "")
        request_id = supplied_request_id if re.fullmatch(r"[A-Za-z0-9_-]{8,64}", supplied_request_id) else secrets.token_hex(12)
        response.headers["X-Request-ID"] = request_id
        if settings.environment.lower() == "production":
            response.headers["Strict-Transport-Security"] = "max-age=31536000; includeSubDomains"
    return response

if settings.environment.lower() == "production":
    app.add_middleware(TrustedHostMiddleware, allowed_hosts=[x.strip() for x in settings.trusted_hosts.split(",") if x.strip()])

app.add_middleware(
    CORSMiddleware,
    allow_origins=[x.strip() for x in settings.cors_origins.split(",") if x.strip()],
    allow_credentials=True,
    allow_methods=["GET", "POST", "PATCH", "OPTIONS"],
    allow_headers=["Authorization", "Content-Type"],
)
from app.api.discovery_upgrade import router as discovery_router
app.include_router(router, prefix=settings.api_prefix)
app.include_router(discovery_router, prefix=settings.api_prefix)


@app.get("/", tags=["system"])
def root():
    return {
        "name": "Arya University",
        "edition": "Public Demonstration Edition",
        "api_docs": "/docs",
        "health": "/healthz",
    }


@app.get("/readyz", tags=["system"])
def readyz():
    """Readiness probe: confirms the configured database accepts a lightweight query."""
    from sqlalchemy import text
    try:
        with engine.connect() as connection:
            connection.execute(text("SELECT 1"))
        if settings.redis_url:
            if _redis is None:
                raise RuntimeError("Redis client is unavailable")
            # FastAPI endpoint is synchronous; execute the async Redis health check in a worker thread.
            import concurrent.futures
            def _redis_ping():
                import redis
                client = redis.Redis.from_url(settings.redis_url, socket_connect_timeout=2, socket_timeout=2)
                try: return bool(client.ping())
                finally: client.close()
            with concurrent.futures.ThreadPoolExecutor(max_workers=1) as pool:
                if not pool.submit(_redis_ping).result(timeout=4):
                    raise RuntimeError("Redis is not ready")
        return {"status": "ready", "database": "reachable", "shared_rate_limiter": "reachable" if settings.redis_url else "development-local"}
    except Exception:
        from fastapi import HTTPException
        raise HTTPException(status_code=503, detail="Database is not ready")


@app.get("/healthz", tags=["system"])
def healthz():
    return {
        "status": "ok",
        "service": "arya-university-api",
        "capabilities": {
            "llm_configured": bool(settings.ai_provider == "openai" and settings.openai_api_key),
            "document_ocr": "optional-local-dependency",
            "malware_scanning": "optional-clamav",
            "payments": "demo-only",
            "identity_verification": "not-integrated",
            "academic_erp": ["examination scheduling", "final grade publication", "transcript", "advisory degree audit"],
            "learning_platform": ["course resources", "assignments", "submissions", "grading", "multiple-choice quizzes"],
            "ai_retrieval": "optional semantic embeddings with lexical fallback" if settings.ai_semantic_retrieval_enabled and settings.openai_api_key else "ranked lexical/hybrid published knowledge-base retrieval; semantic embeddings disabled",
            "global_academic_catalogue": "151 illustrative subject-family taxonomy entries across 12 domains; verified provider offerings are tracked separately",
            "v8_domains": ["outcome-based education", "course outcome attainment", "student success insights", "academic advising plans", "configurable approval workflows", "credential revocation"],
            "v9_domains": ["session revocation", "procurement vendors and purchase orders", "separation of duties", "research publications", "institutional risk register", "policy acknowledgements"],
            "v9_2_domains": ["institutional chart of accounts", "controlled journal posting", "trial balance", "quantity-aware procurement matching", "hybrid ranked knowledge retrieval", "privacy-preserving retrieval telemetry"],
            "v9_1_domains": ["hash-linked governance audit trail", "double-entry journal posting", "department budgets", "vendor due diligence", "goods receipts", "invoice controls", "AI quality evaluation registry"],
            "v7_domains": ["institutional workflows", "research grants", "accreditation evidence", "hostel allocation", "transport routes", "facility bookings", "faculty leave", "career opportunities", "digital credential verification", "command centre"],
        },
    }

# Process-local, bounded aggregate telemetry; no request bodies, paths or identities.
_metrics = {"requests": 0, "server_errors": 0, "duration_ms_total": 0.0}
_metrics_lock = Lock()
@app.middleware("http")
async def aggregate_telemetry(request: Request, call_next):
    start = monotonic()
    status = 500
    try:
        response = await call_next(request)
        status = response.status_code
        return response
    finally:
        with _metrics_lock:
            _metrics["requests"] += 1
            _metrics["server_errors"] += int(status >= 500)
            _metrics["duration_ms_total"] += (monotonic()-start)*1000
