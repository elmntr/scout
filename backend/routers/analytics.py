from fastapi import APIRouter, Depends, HTTPException, Request
from backend.firestore import account_ref, db
from backend.dependencies import get_current_user, limiter
from backend.schemas.analytics import (
    AnalyticsSummaryResponse, AnalyticsVolumeResponse, 
    AnalyticsSendersResponse, AnalyticsDistributionResponse, 
    AnalyticsHoursResponse, VolumeData, SenderData
)
from backend.config import settings
from google.cloud import firestore
from datetime import datetime, timedelta, timezone

router = APIRouter(tags=["analytics"])

@router.get("/accounts/{account_id}/analytics/summary", response_model=AnalyticsSummaryResponse)
@limiter.limit("30/minute")
async def get_account_summary(request: Request, account_id: str, current_user: dict = Depends(get_current_user)):
    user_id = current_user["user_id"]
    emails_coll = account_ref(user_id, account_id).collection("emails")
    
    total = (await emails_coll.count().get())[0][0].value
    urgent = (await emails_coll.where("category", "==", "urgent").count().get())[0][0].value
    spam_promo = (await emails_coll.where("category", "in", ["spam", "promo"]).count().get())[0][0].value
    
    return AnalyticsSummaryResponse(
        total_emails=total,
        urgent_count=urgent,
        auto_labeled_count=0, 
        spam_promo_count=spam_promo
    )

@router.get("/analytics/summary", response_model=AnalyticsSummaryResponse)
@limiter.limit("30/minute")
async def get_all_summary(request: Request, current_user: dict = Depends(get_current_user)):
    user_id = current_user["user_id"]
    emails_coll = db.collection_group("emails").where("user_id", "==", user_id)
    
    total = (await emails_coll.count().get())[0][0].value
    urgent = (await emails_coll.where("category", "==", "urgent").count().get())[0][0].value
    spam_promo = (await emails_coll.where("category", "in", ["spam", "promo"]).count().get())[0][0].value
    
    return AnalyticsSummaryResponse(
        total_emails=total,
        urgent_count=urgent,
        auto_labeled_count=0,
        spam_promo_count=spam_promo
    )

@router.get("/accounts/{account_id}/analytics/volume", response_model=AnalyticsVolumeResponse)
@limiter.limit("30/minute")
async def get_account_volume(request: Request, account_id: str, current_user: dict = Depends(get_current_user)):
    user_id = current_user["user_id"]
    seven_days_ago = datetime.now(timezone.utc) - timedelta(days=7)
    
    query = account_ref(user_id, account_id).collection("emails")\
        .where("received_at", ">=", seven_days_ago)\
        .order_by("received_at")
        
    docs = [d.to_dict() async for d in query.stream()]
    
    volume = {}
    for email in docs:
        date_str = email["received_at"].strftime("%Y-%m-%d")
        volume[date_str] = volume.get(date_str, 0) + 1
        
    return AnalyticsVolumeResponse(
        data=[VolumeData(date=d, count=c) for d, c in sorted(volume.items())]
    )

@router.get("/accounts/{account_id}/analytics/distribution", response_model=AnalyticsDistributionResponse)
@limiter.limit("30/minute")
async def get_account_distribution(request: Request, account_id: str, current_user: dict = Depends(get_current_user)):
    user_id = current_user["user_id"]
    query = account_ref(user_id, account_id).collection("emails")
    
    dist = {}
    async for d in query.stream():
        cat = d.to_dict().get("category", "other")
        dist[cat] = dist.get(cat, 0) + 1
        
    return AnalyticsDistributionResponse(categories=dist)

@router.get("/accounts/{account_id}/analytics/senders", response_model=AnalyticsSendersResponse)
@limiter.limit("30/minute")
async def get_account_senders(request: Request, account_id: str, current_user: dict = Depends(get_current_user)):
    user_id = current_user["user_id"]
    query = account_ref(user_id, account_id).collection("emails")
    
    senders = {}
    async for d in query.stream():
        data = d.to_dict()
        email = data.get("sender_email")
        if not email: continue
        
        if email not in senders:
            senders[email] = {"count": 0, "total_priority": 0}
        
        senders[email]["count"] += 1
        senders[email]["total_priority"] += data.get("priority_score", 0)
        
    sorted_senders = sorted(senders.items(), key=lambda x: x[1]["count"], reverse=True)[:10]
    
    return AnalyticsSendersResponse(
        data=[SenderData(
            email=email, 
            count=s["count"], 
            avg_priority=s["total_priority"] / s["count"]
        ) for email, s in sorted_senders]
    )

@router.get("/accounts/{account_id}/analytics/hours", response_model=AnalyticsHoursResponse)
@limiter.limit("30/minute")
async def get_account_hours(request: Request, account_id: str, current_user: dict = Depends(get_current_user)):
    user_id = current_user["user_id"]
    query = account_ref(user_id, account_id).collection("emails")
    
    hours = {i: 0 for i in range(24)}
    async for d in query.stream():
        data = d.to_dict()
        received_at = data.get("received_at")
        if received_at:
            hours[received_at.hour] += 1
            
    return AnalyticsHoursResponse(hours=hours)
