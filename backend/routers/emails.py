from fastapi import APIRouter, Depends, HTTPException, Query, BackgroundTasks, Request
from typing import Optional, List
import base64
from backend.firestore import db, account_ref, email_ref
from backend.dependencies import get_current_user, limiter
from backend.schemas.email import EmailResponse, EmailUpdate, EmailListResponse, Category
from backend.services import gmail as gmail_service, classifier, rules_engine
from backend.config import settings
from google.cloud import firestore
from loguru import logger
from datetime import datetime, timezone

router = APIRouter(tags=["emails"])

@router.get("/accounts/{account_id}/emails", response_model=EmailListResponse)
@limiter.limit("60/minute")
async def list_account_emails(
    request: Request,
    account_id: str,
    category: Optional[Category] = None,
    sort: str = "priority_score",
    order: str = "desc",
    search: Optional[str] = Query(None, max_length=100),
    page_size: int = Query(25, ge=1, le=100),
    cursor: Optional[str] = None,
    current_user: dict = Depends(get_current_user)
):
    user_id = current_user["user_id"]
    query = account_ref(user_id, account_id).collection("emails")
    
    return await _execute_email_query(query, user_id, account_id, category, sort, order, search, page_size, cursor)

@router.get("/emails", response_model=EmailListResponse)
@limiter.limit("60/minute")
async def list_all_emails(
    request: Request,
    category: Optional[Category] = None,
    sort: str = "priority_score",
    order: str = "desc",
    search: Optional[str] = Query(None, max_length=100),
    page_size: int = Query(25, ge=1, le=100),
    cursor: Optional[str] = None,
    account_id: Optional[str] = None,
    current_user: dict = Depends(get_current_user)
):
    user_id = current_user["user_id"]
    
    if account_id:
        query = account_ref(user_id, account_id).collection("emails")
    else:
        query = db.collection_group("emails").where("user_id", "==", user_id)

    return await _execute_email_query(query, user_id, None, category, sort, order, search, page_size, cursor)

async def _execute_email_query(query, user_id, account_id, category, sort, order, search, page_size, cursor):
    if category:
        query = query.where("category", "==", category)
    
    if search:
        query = query.where("subject", ">=", search).where("subject", "<=", search + "\uf8ff")
    
    direction = firestore.Query.DESCENDING if order == "desc" else firestore.Query.ASCENDING
    
    if sort == "priority":
        sort = "priority_score"
    elif sort == "newest":
        sort = "received_at"
    elif sort == "sender":
        sort = "sender_name"
        
    query = query.order_by(sort, direction=direction)
    
    if cursor:
        try:
            path = base64.b64decode(cursor).decode()
            last_doc = await db.document(path).get()
            if last_doc.exists:
                query = query.start_after(last_doc)
        except Exception as e:
            logger.error(f"Invalid cursor: {e}")
            raise HTTPException(status_code=400, detail="Invalid cursor")
            
    query = query.limit(page_size)
    
    docs = [d async for d in query.stream()]
    
    items = []
    for d in docs:
        data = d.to_dict()
        if "account_id" not in data:
            parts = d.reference.path.split('/')
            data["account_id"] = parts[3]
        items.append(EmailResponse(**data))

    next_cursor = None
    if len(docs) == page_size:
        next_cursor = base64.b64encode(docs[-1].reference.path.encode()).decode()
        
    return EmailListResponse(items=items, next_cursor=next_cursor)

@router.get("/accounts/{account_id}/emails/{id}", response_model=EmailResponse)
@limiter.limit("60/minute")
async def get_email(request: Request, account_id: str, id: str, current_user: dict = Depends(get_current_user)):
    user_id = current_user["user_id"]
    doc = await email_ref(user_id, account_id, id).get()
    if not doc.exists:
        raise HTTPException(status_code=404, detail="Email not found")
    data = doc.to_dict()
    data["account_id"] = account_id
    return EmailResponse(**data)

@router.patch("/accounts/{account_id}/emails/{id}", response_model=EmailResponse)
async def update_email(account_id: str, id: str, email_update: EmailUpdate, current_user: dict = Depends(get_current_user)):
    user_id = current_user["user_id"]
    doc_ref = email_ref(user_id, account_id, id)
    doc = await doc_ref.get()
    if not doc.exists:
        raise HTTPException(status_code=404, detail="Email not found")
    
    update_data = email_update.model_dump(exclude_unset=True)
    await doc_ref.update(update_data)
    
    updated_doc = await doc_ref.get()
    data = updated_doc.to_dict()
    data["account_id"] = account_id
    return EmailResponse(**data)

@router.post("/accounts/{account_id}/emails/{id}/rescout", response_model=EmailResponse)
@limiter.limit("10/minute")
async def rescout_email(request: Request, account_id: str, id: str, current_user: dict = Depends(get_current_user)):
    user_id = current_user["user_id"]
    doc_ref = email_ref(user_id, account_id, id)
    doc = await doc_ref.get()
    if not doc.exists:
        raise HTTPException(status_code=404, detail="Email not found")
    
    email_data = doc.to_dict()
    acc_doc = await account_ref(user_id, account_id).get()
    account = acc_doc.to_dict()
    
    classifications = await classifier.classify_emails([email_data])
    if not classifications:
        raise HTTPException(status_code=500, detail="Classification failed")
    
    classification = classifications[0]
    
    rules_stream = account_ref(user_id, account_id).collection("rules")\
        .where("enabled", "==", True).order_by("order").stream()
    rules = [r.to_dict() async for r in rules_stream]
    
    final_class = rules_engine.apply(rules, email_data, classification)
    
    update_data = {
        "category": final_class["category"],
        "priority_score": final_class["priority"],
        "tags": final_class["tags"],
        "ai_reasoning": final_class["reasoning"],
        "processed_at": datetime.now(timezone.utc)
    }
    await doc_ref.update(update_data)
    
    updated_doc = await doc_ref.get()
    data = updated_doc.to_dict()
    data["account_id"] = account_id
    return EmailResponse(**data)
