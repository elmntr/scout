import google.generativeai as genai
import json
import re
import asyncio
from typing import List, Dict
from loguru import logger

from ..config import settings

SYSTEM_PROMPT = """
You are an email classification system. You will receive a JSON array of emails.
For each email, return a JSON array of classification objects.
You must return ONLY a valid JSON array — no explanation, no markdown, no preamble.

Categories:
- work: professional, business, from colleagues, clients, employers, job-related
- finance: banking, invoices, bills, payment confirmations, tax, insurance
- social: personal messages from friends or family, social network notifications about real interactions
- promo: newsletters, marketing, product announcements, promotional offers
- spam: unsolicited, suspicious, phishing attempts, lottery, unknown senders with odd domains
- urgent: anything requiring action within 24 hours, deadline-based, expiry warnings
- other: none of the above

Priority scoring (0–100):
- 85–100: Urgent. Deadlines, action required, expiring access, responses needed today.
- 60–84: Important. Work communications, financial alerts, messages from known contacts.
- 30–59: Normal. Order updates, reminders, informational messages.
- 0–29: Low value. Newsletters, promotions, social platform digests, spam.

For each email return:
{
  "id": "<same id from input>",
  "category": "<category>",
  "tags": ["<up to 2 tags from the category list>"],
  "priority": <integer 0–100>,
  "reasoning": "<one sentence, max 120 chars, explaining the score>"
}
"""

USER_PROMPT_TEMPLATE = """
Classify these emails:
{emails_json}
"""

VALID_CATEGORIES = ["work", "finance", "social", "promo", "spam", "urgent", "other"]

def sanitize_email(e: Dict) -> Dict:
    """Sanitize and truncate email fields before sending to Gemini."""
    return {
        "id": e["id"],
        "subject": e["subject"][:300],
        "sender_name": e.get("sender_name", "")[:100],
        "sender_email": e.get("sender_email", "")[:320],
        "snippet": re.sub(r"<[^>]+>", "", e.get("snippet") or "")[:300],
    }

async def classify_emails(emails: List[Dict]) -> List[Dict]:
    """
    Classify a batch of emails using Gemini.
    
    Args:
        emails: list of { id, subject, sender_name, sender_email, snippet }
        
    Returns: 
        list of { id, category, tags, priority, reasoning }
    """
    if not emails:
        return []

    safe_emails = [sanitize_email(e) for e in emails]

    try:
        genai.configure(api_key=settings.gemini_api_key.get_secret_value())
        model = genai.GenerativeModel(
            model_name=settings.gemini_model,
            system_instruction=SYSTEM_PROMPT,
        )

        logger.info(f"Sending batch of {len(safe_emails)} emails to Gemini ({settings.gemini_model})...")
        
        response = await asyncio.wait_for(
            model.generate_content_async(
                USER_PROMPT_TEMPLATE.format(emails_json=json.dumps(safe_emails))
            ),
            timeout=30.0
        )

        # Parse and validate response
        text = response.text.strip()
        # Strip markdown code fences if present
        text = re.sub(r"^```json\s*|```$", "", text, flags=re.MULTILINE).strip()
        
        try:
            results = json.loads(text)
        except json.JSONDecodeError as e:
            logger.error(f"Gemini returned invalid JSON: {e}")
            logger.debug(f"Raw text: {text}")
            # Fallback for the whole batch
            return [{"id": e["id"], "category": "other", "tags": [], "priority": 30, "reasoning": "Error parsing AI response"} for e in safe_emails]

        # Validate each result
        valid_results = []
        result_map = {r.get("id"): r for r in results if isinstance(r, dict)}
        
        for email in safe_emails:
            r = result_map.get(email["id"])
            if not r:
                # Fallback if missing from response
                valid_results.append({
                    "id": email["id"],
                    "category": "other",
                    "tags": [],
                    "priority": 30,
                    "reasoning": "Missing from AI response"
                })
                continue
            
            # Ensure priority is integer 0-100
            if not isinstance(r.get("priority"), int):
                try:
                    r["priority"] = int(r.get("priority", 30))
                except (ValueError, TypeError):
                    r["priority"] = 30
            r["priority"] = max(0, min(100, r["priority"]))
            
            # Ensure valid category
            if r.get("category") not in VALID_CATEGORIES:
                r["category"] = "other"
            
            # Ensure tags is list
            if not isinstance(r.get("tags"), list):
                r["tags"] = []
            
            # Ensure reasoning is string
            if not isinstance(r.get("reasoning"), str):
                r["reasoning"] = ""
            
            valid_results.append({
                "id": email["id"],
                "category": r["category"],
                "tags": r["tags"][:2],
                "priority": r["priority"],
                "reasoning": r["reasoning"][:120]
            })

        return valid_results

    except asyncio.TimeoutError:
        logger.error("Gemini API call timed out")
        return [{"id": e["id"], "category": "other", "tags": [], "priority": 30, "reasoning": "AI classification timed out"} for e in safe_emails]
    except Exception as e:
        logger.error(f"Gemini classification failed: {e}")
        return [{"id": e["id"], "category": "other", "tags": [], "priority": 30, "reasoning": f"AI error: {str(e)}"} for e in safe_emails]
