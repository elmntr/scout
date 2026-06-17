from fastapi import APIRouter, Depends, Query, HTTPException, Request
from typing import Optional
import base64
from backend.firestore import account_ref, db
from backend.dependencies import get_current_user, limiter
from backend.schemas.scan_log import ScanLogListResponse, ScanLogResponse
from google.cloud import firestore

router = APIRouter(tags=["logs"])

async def get_logs_base(query, page_size, cursor):
    if cursor:
        try:
            # next_cursor is the base64 encoded document path
            path = base64.b64decode(cursor).decode()
            last_doc = await db.document(path).get()
            if last_doc.exists:
                query = query.start_after(last_doc)
        except Exception as e:
            raise HTTPException(status_code=400, detail="Invalid cursor")

    query = query.limit(page_size)
    docs = [d async for d in query.stream()]
    
    items = []
    for d in docs:
        data = d.to_dict()
        items.append(ScanLogResponse(**data))
        
    next_cursor = None
    if len(docs) == page_size:
        # Encode the full path of the last document
        next_cursor = base64.b64encode(docs[-1].reference.path.encode()).decode()
        
    return ScanLogListResponse(items=items, next_cursor=next_cursor)

@router.get("/accounts/{account_id}/logs", response_model=ScanLogListResponse)
@limiter.limit("60/minute")
async def list_account_logs(
    request: Request,
    account_id: str,
    page_size: int = Query(25, ge=1, le=100),
    cursor: Optional[str] = None,
    current_user: dict = Depends(get_current_user)
):
    user_id = current_user["user_id"]
    query = account_ref(user_id, account_id).collection("scan_logs").order_by("started_at", direction=firestore.Query.DESCENDING)
    return await get_logs_base(query, page_size, cursor)

@router.get("/logs", response_model=ScanLogListResponse)
@limiter.limit("60/minute")
async def list_all_logs(
    request: Request,
    trigger: Optional[str] = None,
    page_size: int = Query(25, ge=1, le=100),
    cursor: Optional[str] = None,
    current_user: dict = Depends(get_current_user)
):
    user_id = current_user["user_id"]
    # Collection group query requires the collection name to be "scan_logs"
    query = db.collection_group("scan_logs").where("user_id", "==", user_id)
    
    if trigger:
        query = query.where("trigger", "==", trigger)
        
    query = query.order_by("started_at", direction=firestore.Query.DESCENDING)
    return await get_logs_base(query, page_size, cursor)
