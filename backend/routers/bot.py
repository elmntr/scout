from fastapi import APIRouter, Depends, HTTPException, Header, BackgroundTasks, Request
from backend.dependencies import get_current_user, limiter
from backend.services.scan import run_scan, run_scan_all
from backend.firestore import db, user_ref, account_ref
from backend.config import settings
import hmac
import hashlib

router = APIRouter(prefix="/bot", tags=["bot"])

@router.get("/status")
@limiter.limit("30/minute")
async def get_bot_status(request: Request, current_user: dict = Depends(get_current_user)):
    user_id = current_user["user_id"]
    accounts = user_ref(user_id).collection("accounts").stream()
    
    status = []
    async for acc in accounts:
        data = acc.to_dict()
        status.append({
            "account_id": acc.id,
            "email": data.get("gmail_email"),
            "last_scanned_at": data.get("last_scanned_at"),
            "paused": data.get("paused", False)
        })
    return status

@router.post("/scan/{account_id}", status_code=202)
@limiter.limit(settings.rate_limit_scan)
async def manual_scan(request: Request, account_id: str, background_tasks: BackgroundTasks, current_user: dict = Depends(get_current_user)):
    user_id = current_user["user_id"]
    background_tasks.add_task(run_scan, user_id, account_id, "manual")
    return {"message": "Scan started"}

@router.post("/scan-all", status_code=202)
async def scan_all(x_scout_scheduler_secret: str = Header(...)):
    # Validate secret
    expected = settings.cloud_scheduler_secret.get_secret_value()
    if not hmac.compare_digest(x_scout_scheduler_secret, expected):
        raise HTTPException(status_code=403, detail="Invalid secret")
    
    await run_scan_all()
    return {"message": "Scan all started"}

@router.post("/pause/{account_id}")
async def pause_account(account_id: str, current_user: dict = Depends(get_current_user)):
    user_id = current_user["user_id"]
    await account_ref(user_id, account_id).update({"paused": True})
    return {"paused": True}

@router.post("/resume/{account_id}")
async def resume_account(account_id: str, current_user: dict = Depends(get_current_user)):
    user_id = current_user["user_id"]
    await account_ref(user_id, account_id).update({"paused": False})
    return {"paused": False}
