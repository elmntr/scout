from fastapi import APIRouter, Depends, HTTPException, Request
from backend.firestore import db, account_ref, rule_ref
from backend.dependencies import get_current_user, limiter
from backend.schemas.rule import RuleCreate, RuleUpdate, RuleResponse, RuleReorderRequest
from backend.config import settings
import uuid
from datetime import datetime, timezone
from typing import List

router = APIRouter(prefix="/accounts/{account_id}/rules", tags=["rules"])

@router.get("", response_model=List[RuleResponse])
@limiter.limit("60/minute")
async def list_rules(request: Request, account_id: str, current_user: dict = Depends(get_current_user)):
    user_id = current_user["user_id"]
    rules_stream = account_ref(user_id, account_id).collection("rules").order_by("order").stream()
    
    rules = []
    async for r in rules_stream:
        data = r.to_dict()
        data["rule_id"] = r.id
        rules.append(RuleResponse(**data))
    return rules

@router.post("", response_model=RuleResponse)
@limiter.limit("60/minute")
async def create_rule(request: Request, account_id: str, rule: RuleCreate, current_user: dict = Depends(get_current_user)):
    user_id = current_user["user_id"]
    rule_id = str(uuid.uuid4())
    rule_data = rule.model_dump()
    rule_data["created_at"] = datetime.now(timezone.utc)
    
    await rule_ref(user_id, account_id, rule_id).set(rule_data)
    
    rule_data["rule_id"] = rule_id
    return RuleResponse(**rule_data)

@router.patch("/{rule_id}", response_model=RuleResponse)
@limiter.limit("60/minute")
async def update_rule(request: Request, account_id: str, rule_id: str, rule_update: RuleUpdate, current_user: dict = Depends(get_current_user)):
    user_id = current_user["user_id"]
    doc_ref = rule_ref(user_id, account_id, rule_id)
    doc = await doc_ref.get()
    if not doc.exists:
        raise HTTPException(status_code=404, detail="Rule not found")
    
    update_data = rule_update.model_dump(exclude_unset=True)
    await doc_ref.update(update_data)
    
    updated_doc = await doc_ref.get()
    data = updated_doc.to_dict()
    data["rule_id"] = rule_id
    return RuleResponse(**data)

@router.delete("/{rule_id}")
@limiter.limit("60/minute")
async def delete_rule(request: Request, account_id: str, rule_id: str, current_user: dict = Depends(get_current_user)):
    user_id = current_user["user_id"]
    await rule_ref(user_id, account_id, rule_id).delete()
    return {"message": "Rule deleted"}

@router.post("/reorder")
@limiter.limit("30/minute")
async def reorder_rules(request: Request, account_id: str, request_data: RuleReorderRequest, current_user: dict = Depends(get_current_user)):
    user_id = current_user["user_id"]
    # Update each rule's order in a batch
    batch = db.batch()
    for index, rule_id in enumerate(request_data.rule_ids):
        doc_ref = rule_ref(user_id, account_id, rule_id)
        batch.update(doc_ref, {"order": index})
    await batch.commit()
    return {"message": "Rules reordered"}
