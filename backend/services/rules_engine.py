from typing import List, Dict, Any
from loguru import logger

def apply(rules: List[Dict[str, Any]], raw_email: Dict[str, Any], classification: Dict[str, Any]) -> Dict[str, Any]:
    """
    Apply custom rules to modify the AI classification.
    
    Args:
        rules: List of rule dicts (condition, value, action, parameter, enabled, order)
        raw_email: The raw email data (subject, sender_name, sender_email, body_preview)
        classification: The AI-generated classification (category, priority, tags, reasoning)
        
    Returns:
        Modified classification dict.
    """
    # Create a copy to avoid mutating the original
    result = classification.copy()
    
    # Track if category has been overridden (first match wins for overrides)
    category_overridden = False
    
    # Ensure rules are sorted by order
    sorted_rules = sorted([r for r in rules if r.get("enabled", True)], key=lambda x: x.get("order", 0))

    for rule in sorted_rules:
        condition = rule.get("condition")
        value = rule.get("value", "").lower()
        action = rule.get("action")
        parameter = rule.get("parameter")

        # 1. Check if rule matches
        match = False
        if condition == "sender_contains":
            sender = (raw_email.get("sender_email", "") + " " + raw_email.get("sender_name", "")).lower()
            if value in sender:
                match = True
        elif condition == "subject_contains":
            if value in raw_email.get("subject", "").lower():
                match = True
        elif condition == "body_contains":
            if value in raw_email.get("body_preview", "").lower():
                match = True

        if not match:
            continue

        # 2. Apply action
        logger.debug(f"Rule match: {condition}='{value}' -> {action}")
        
        if action == "override_category" and not category_overridden:
            result["category"] = str(parameter)
            category_overridden = True
            result["reasoning"] = f"Rule: Category overridden to {parameter}. " + result.get("reasoning", "")
            
        elif action == "boost_score":
            try:
                boost = int(parameter)
                result["priority"] = min(100, result["priority"] + boost)
                result["reasoning"] = f"Rule: Score boosted by {boost}. " + result.get("reasoning", "")
            except (ValueError, TypeError):
                pass
                
        elif action == "reduce_score":
            try:
                reduction = int(parameter)
                result["priority"] = max(0, result["priority"] - reduction)
                result["reasoning"] = f"Rule: Score reduced by {reduction}. " + result.get("reasoning", "")
            except (ValueError, TypeError):
                pass

    return result
