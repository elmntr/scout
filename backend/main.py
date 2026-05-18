from fastapi import FastAPI
from starlette.middleware.sessions import SessionMiddleware
from .config import settings
from .routers import auth, accounts
from loguru import logger

app = FastAPI(title="Scout API", version="0.1.0")

app.add_middleware(
    SessionMiddleware, 
    secret_key=settings.app_secret_key.get_secret_value()
)

app.include_router(auth.router)
app.include_router(accounts.router)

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
