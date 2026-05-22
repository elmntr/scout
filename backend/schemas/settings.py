from pydantic import BaseModel, Field
from typing import Optional

class SettingsUpdate(BaseModel):
    telegram_token: Optional[str] = None
    telegram_chat_id: Optional[str] = None
    alerts_enabled: Optional[bool] = None
    alert_threshold: Optional[int] = Field(None, ge=0, le=100)
    scan_interval_min: Optional[int] = Field(None, ge=1)
    bot_paused: Optional[bool] = None

class SettingsResponse(BaseModel):
    alerts_enabled: bool
    alert_threshold: int
    scan_interval_min: int
    bot_paused: bool
    # Note: telegram_token and chat_id are NOT returned for security
