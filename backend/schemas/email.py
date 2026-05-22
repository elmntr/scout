from pydantic import BaseModel, Field
from typing import List, Optional
from datetime import datetime
from enum import Enum

class Category(str, Enum):
    work = "work"
    finance = "finance"
    social = "social"
    promo = "promo"
    spam = "spam"
    urgent = "urgent"
    other = "other"

class EmailResponse(BaseModel):
    id: str
    thread_id: str
    user_id: str
    account_id: str
    subject: str
    sender_name: str
    sender_email: str
    received_at: datetime
    snippet: str
    body_preview: str
    category: Category
    priority_score: int
    tags: List[str]
    ai_reasoning: str
    labels_applied: List[str]
    is_read: bool
    alert_sent: bool
    processed_at: datetime

class EmailUpdate(BaseModel):
    is_read: Optional[bool] = None
    category: Optional[Category] = None

class EmailListResponse(BaseModel):
    items: List[EmailResponse]
    next_cursor: Optional[str] = None
