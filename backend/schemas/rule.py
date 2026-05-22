from pydantic import BaseModel, Field
from typing import Optional, Union, List
from enum import Enum
from datetime import datetime

class ConditionType(str, Enum):
    sender_contains = "sender_contains"
    subject_contains = "subject_contains"
    body_contains = "body_contains"

class ActionType(str, Enum):
    override_category = "override_category"
    boost_score = "boost_score"
    reduce_score = "reduce_score"

class RuleCreate(BaseModel):
    condition: ConditionType
    value: str = Field(..., min_length=1, max_length=200, strip_whitespace=True)
    action: ActionType
    parameter: Union[str, int] = Field(...)
    enabled: bool = True
    order: int = 0

class RuleUpdate(BaseModel):
    condition: Optional[ConditionType] = None
    value: Optional[str] = Field(None, min_length=1, max_length=200, strip_whitespace=True)
    action: Optional[ActionType] = None
    parameter: Optional[Union[str, int]] = None
    enabled: Optional[bool] = None

class RuleResponse(RuleCreate):
    rule_id: str
    created_at: datetime

class RuleReorderRequest(BaseModel):
    rule_ids: List[str]
