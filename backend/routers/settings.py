from fastapi import APIRouter, Depends, HTTPException, Request
from backend.firestore import user_ref
from backend.dependencies import get_current_user, limiter
from backend.schemas.settings import SettingsUpdate, SettingsResponse
from backend.services.token_crypto import encrypt_token
from backend.services.alerter import send_alert
from datetime import datetime, timezone
from loguru import logger

router = APIRouter(prefix="/settings", tags=["settings"])

@router.get("", response_model=SettingsResponse)
@limiter.limit("60/minute")
async def get_settings(request: Request, current_user: dict = Depends(get_current_user)):
    user_id = current_user["user_id"]
    doc = await user_ref(user_id).collection("settings").document("settings").get()
    
    # Defaults if settings not initialized
    data = doc.to_dict() or {
        "alerts_enabled": False,
        "alert_threshold": 85,
        "scan_interval_min": 5,
        "bot_paused": False
    }
    return SettingsResponse(**data)

@router.patch("", response_model=SettingsResponse)
@limiter.limit("60/minute")
async def update_settings(request: Request, update: SettingsUpdate, current_user: dict = Depends(get_current_user)):
    user_id = current_user["user_id"]
    doc_ref = user_ref(user_id).collection("settings").document("settings")
    
    update_data = update.model_dump(exclude_unset=True)
    
    if "telegram_token" in update_data:
        update_data["telegram_token_encrypted"] = encrypt_token(update_data.pop("telegram_token"))
    
    update_data["updated_at"] = datetime.now(timezone.utc)
        
    await doc_ref.set(update_data, merge=True)
    return await get_settings(request, current_user)

@router.post("/telegram/test")
@limiter.limit("3/minute")
async def test_telegram(request: Request, current_user: dict = Depends(get_current_user)):
    user_id = current_user["user_id"]
    doc = await user_ref(user_id).collection("settings").document("settings").get()
    if not doc.exists:
        raise HTTPException(status_code=404, detail="Settings not found")
    
    settings = doc.to_dict()
    
    # Fake email data for test
    test_email = {
        "id": "test_id",
        "thread_id": "test_thread",
        "subject": "Scout Test Alert",
        "sender_name": "Scout Bot",
        "sender_email": "bot@scout.ai",
        "priority_score": 100,
        "category": "urgent"
    }
    
    success = await send_alert(settings, test_email, {"display_name": "Test"})
    if not success:
        raise HTTPException(status_code=500, detail="Failed to send Telegram message")
        
    return {"success": True}
