from pydantic import BaseModel
from typing import List, Dict

class AnalyticsSummaryResponse(BaseModel):
    total_emails: int
    urgent_count: int
    auto_labeled_count: int
    spam_promo_count: int

class VolumeData(BaseModel):
    date: str
    count: int

class AnalyticsVolumeResponse(BaseModel):
    data: List[VolumeData]

class SenderData(BaseModel):
    email: str
    count: int
    avg_priority: float

class AnalyticsSendersResponse(BaseModel):
    data: List[SenderData]

class AnalyticsDistributionResponse(BaseModel):
    categories: Dict[str, int]

class AnalyticsHoursResponse(BaseModel):
    hours: Dict[int, int]
