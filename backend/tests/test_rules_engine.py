import pytest
from backend.services.rules_engine import apply

def test_no_rules():
    raw = {"subject": "Test"}
    classification = {"category": "work", "priority": 50, "reasoning": "AI"}
    result = apply([], raw, classification)
    assert result == classification

def test_sender_contains():
    rules = [{
        "condition": "sender_contains",
        "value": "boss",
        "action": "boost_score",
        "parameter": 30,
        "order": 1,
        "enabled": True
    }]
    raw = {"sender_email": "big_boss@company.com", "sender_name": "John Boss"}
    classification = {"category": "work", "priority": 50, "reasoning": "AI"}
    result = apply(rules, raw, classification)
    assert result["priority"] == 80
    assert "boosted by 30" in result["reasoning"]

def test_subject_contains():
    rules = [{
        "condition": "subject_contains",
        "value": "invoice",
        "action": "override_category",
        "parameter": "finance",
        "order": 1,
        "enabled": True
    }]
    raw = {"subject": "Your Monthly Invoice #123"}
    classification = {"category": "other", "priority": 30, "reasoning": "AI"}
    result = apply(rules, raw, classification)
    assert result["category"] == "finance"

def test_multiple_rules_and_order():
    rules = [
        {
            "condition": "sender_contains",
            "value": "mom",
            "action": "override_category",
            "parameter": "social",
            "order": 2,
            "enabled": True
        },
        {
            "condition": "subject_contains",
            "value": "dinner",
            "action": "boost_score",
            "parameter": 20,
            "order": 1,
            "enabled": True
        }
    ]
    raw = {"sender_email": "mom@gmail.com", "subject": "Dinner tonight?"}
    classification = {"category": "other", "priority": 40, "reasoning": "AI"}
    
    result = apply(rules, raw, classification)
    # Both should apply
    assert result["priority"] == 60
    assert result["category"] == "social"
    # Reasoning should show both (prepended)
    assert "social" in result["reasoning"]
    assert "20" in result["reasoning"]

def test_clamping():
    rules = [{"condition": "subject_contains", "value": "x", "action": "boost_score", "parameter": 1000, "order": 1}]
    raw = {"subject": "x"}
    classification = {"category": "work", "priority": 50}
    result = apply(rules, raw, classification)
    assert result["priority"] == 100

    rules = [{"condition": "subject_contains", "value": "x", "action": "reduce_score", "parameter": 1000, "order": 1}]
    result = apply(rules, raw, classification)
    assert result["priority"] == 0

def test_disabled_rule():
    rules = [{
        "condition": "sender_contains",
        "value": "boss",
        "action": "boost_score",
        "parameter": 30,
        "order": 1,
        "enabled": False
    }]
    raw = {"sender_email": "boss@co.com"}
    classification = {"category": "work", "priority": 50}
    result = apply(rules, raw, classification)
    assert result["priority"] == 50
