import sys
from fastapi import FastAPI, Request
from fastapi.middleware.cors import CORSMiddleware
from starlette.middleware.sessions import SessionMiddleware
from slowapi import _rate_limit_exceeded_handler
from slowapi.errors import RateLimitExceeded
from loguru import logger

from backend.config import settings
from backend.routers import auth, accounts, bot, emails, rules, settings as settings_router, logs, analytics
from backend.dependencies import limiter

# ─── Logging Setup ───────────────────────────────────────────
logger.remove()
logger.add(
    sys.stdout, 
    format="{time:YYYY-MM-DD HH:mm:ss} | {level} | {module}:{function} | {message}", 
    level="INFO"
)
logger.add(
    "logs/app.log",
    rotation="10 MB",
    retention=5,
    compression="zip",
    level="INFO",
    format="{time:YYYY-MM-DD HH:mm:ss} | {level} | {module}:{function} | {message}",
    filter=lambda record: all(k not in record["message"].lower() for k in ["token", "key", "secret", "password"])
)

app = FastAPI(title="Scout API", version="0.1.0")

# ─── Rate Limiting ────────────────────────────────────────────
app.state.limiter = limiter
app.add_exception_handler(RateLimitExceeded, _rate_limit_exceeded_handler)

# ─── CORS ─────────────────────────────────────────────────────
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.allowed_origins.split(","),
    allow_credentials=True,
    allow_methods=["GET", "POST", "PATCH", "DELETE"],
    allow_headers=["Content-Type", "X-CSRF-Token"],
)

# ─── Session ──────────────────────────────────────────────────
app.add_middleware(
    SessionMiddleware, 
    secret_key=settings.app_secret_key.get_secret_value()
)

# ─── Security Headers ─────────────────────────────────────────
@app.middleware("http")
async def add_security_headers(request: Request, call_next):
    response = await call_next(request)
    response.headers["X-Content-Type-Options"] = "nosniff"
    response.headers["X-Frame-Options"] = "DENY"
    response.headers["X-XSS-Protection"] = "1; mode=block"
    response.headers["Referrer-Policy"] = "strict-origin-when-cross-origin"
    response.headers["Permissions-Policy"] = "geolocation=(), camera=(), microphone=()"
    response.headers["Content-Security-Policy"] = (
        "default-src 'self'; "
        "script-src 'self'; "
        "style-src 'self' 'unsafe-inline'; "
        "img-src 'self' data:; "
        "connect-src 'self'; "
        "frame-ancestors 'none';"
    )
    if settings.app_env == "production":
        response.headers["Strict-Transport-Security"] = "max-age=31536000; includeSubDomains"
    return response

app.include_router(auth.router)
app.include_router(accounts.router)
app.include_router(bot.router)
app.include_router(emails.router)
app.include_router(rules.router)
app.include_router(settings_router.router)
app.include_router(logs.router)
app.include_router(analytics.router)
@app.get("/health")
async def health_check():
    """Health check endpoint to verify backend status and environment."""
    return {
        "status": "ok",
        "env": settings.app_env,
        "project_id": settings.gcp_project_id
    }

if __name__ == "__main__":
    import uvicorn
    uvicorn.run("backend.main:app", host="0.0.0.0", port=8000, reload=True)
