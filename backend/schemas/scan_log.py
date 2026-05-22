from pydantic import BaseModel
from typing import Optional, List
from datetime import datetime

class ScanLogResponse(BaseModel):
    log_id: str
    started_at: datetime
    ended_at: Optional[datetime]
    emails_found: int
    emails_new: int
    emails_skipped: int
    alerts_sent: int
    errors: List[str]
    trigger: str
    duration_seconds: Optional[float]

class ScanLogListResponse(BaseModel):
    items: List[ScanLogResponse]
    next_cursor: Optional[str] = None
