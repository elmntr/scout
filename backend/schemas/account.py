from pydantic import BaseModel, Field, EmailStr
from datetime import datetime
from typing import Optional

class AccountBase(BaseModel):
    display_name: str = Field(..., min_length=1, max_length=50)
    color: str = Field("#FF5C2E", pattern="^#[0-9a-fA-F]{6}$")
    scan_interval_min: int = Field(5, ge=1, le=1440)
    paused: bool = False
    label_prefix: str = Field("Scout", min_length=1, max_length=20)

class AccountUpdate(BaseModel):
    display_name: Optional[str] = Field(None, min_length=1, max_length=50)
    color: Optional[str] = Field(None, pattern="^#[0-9a-fA-F]{6}$")
    scan_interval_min: Optional[int] = Field(None, ge=1, le=1440)
    paused: Optional[bool] = None
    label_prefix: Optional[str] = Field(None, min_length=1, max_length=20)

class AccountResponse(AccountBase):
    account_id: str
    gmail_email: EmailStr
    connected_at: datetime
    last_scanned_at: Optional[datetime] = None

    class Config:
        from_attributes = True
