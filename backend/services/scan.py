import asyncio
import uuid
from datetime import datetime, timezone
from loguru import logger
from backend.firestore import db, user_ref, account_ref, email_ref, log_ref
from backend.services import gmail as gmail_service, classifier, rules_engine, alerter

async def run_scan_all():
    """Called by POST /bot/scan-all (Cloud Scheduler trigger)."""
    # Fetch all accounts across all users
    accounts = db.collection_group("accounts").where("paused", "==", False).stream()
    
    tasks = []
    async for acc in accounts:
        # Get user_id from path: /users/{user_id}/accounts/{account_id}
        tasks.append(run_scan(acc.reference.parent.parent.id, acc.id, "scheduled"))
    
    if tasks:
        await asyncio.gather(*tasks, return_exceptions=True)

async def run_scan(user_id: str, account_id: str, trigger: str = "scheduled"):
    log_id = str(uuid.uuid4())
    log_data = {
        "log_id": log_id,
        "user_id": user_id,
        "started_at": datetime.now(timezone.utc),
        "ended_at": None,
        "emails_found": 0,
        "emails_new": 0,
        "emails_skipped": 0,
        "alerts_sent": 0,
        "errors": [],
        "trigger": trigger,
        "duration_seconds": None,
    }
    # Create log document
    log_doc = log_ref(user_id, account_id, log_id)
    await log_doc.set(log_data)

    try:
        # 1. Get account doc
        logger.debug("Getting account doc")
        acc_doc = await account_ref(user_id, account_id).get()
        if not acc_doc.exists:
            raise ValueError(f"Account {account_id} not found")
        account = acc_doc.to_dict()

        # 2. Fetch recent emails from Gmail
        logger.debug("Fetching recent emails")
        raw_emails = await gmail_service.fetch_recent_emails(user_id, account, max_results=20)
        log_data["emails_found"] = len(raw_emails)

        # 3. Deduplicate
        logger.debug(f"Deduplicating {len(raw_emails)} emails")
        new_emails = []
        for e in raw_emails:
            doc_ref = email_ref(user_id, account_id, e["id"])
            doc = await doc_ref.get()
            if doc.exists:
                log_data["emails_skipped"] += 1
            else:
                new_emails.append(e)

        if not new_emails:
            # Still update log to say finished
            log_data["ended_at"] = datetime.now(timezone.utc)
            log_data["duration_seconds"] = (log_data["ended_at"] - log_data["started_at"]).total_seconds()
            await log_doc.update(log_data)
            return

        # 4. Classify all new emails in one Gemini call
        classifications = await classifier.classify_emails(new_emails)
        class_map = {c["id"]: c for c in classifications}

        # 5. Fetch rules for this account
        logger.debug(f"Fetching rules for account {account_id}")
        rules_query = account_ref(user_id, account_id).collection("rules")\
            .where("enabled", "==", True).order_by("order")
        
        rules = [r.to_dict() async for r in rules_query.stream()]
        logger.debug(f"Rules fetched: {len(rules)}")


        # 6. Process each email
        settings_doc = await user_ref(user_id).collection("settings").document("settings").get()
        settings = settings_doc.to_dict() or {}
        alerts_sent = 0

        for raw in new_emails:
            classification = class_map.get(raw["id"],
                {"category": "other", "priority": 30, "tags": [], "reasoning": ""})

            # Apply custom rules
            classification = rules_engine.apply(rules, raw, classification)

            # Save to Firestore
            email_data = {
                "id": raw["id"],
                "thread_id": raw["thread_id"],
                "user_id": user_id,
                "account_id": account_id,
                "subject": raw["subject"],
                "sender_name": raw["sender_name"],
                "sender_email": raw["sender_email"],
                "received_at": raw["received_at"],
                "snippet": raw["snippet"],
                "body_preview": raw.get("body_preview", ""),
                "category": classification["category"],
                "priority_score": classification["priority"],
                "tags": classification["tags"],
                "ai_reasoning": classification["reasoning"],
                "labels_applied": [],
                "is_read": raw["is_read"],
                "alert_sent": False,
                "processed_at": datetime.now(timezone.utc),
            }
            await email_ref(user_id, account_id, raw["id"]).set(email_data)

            # Apply Gmail label using account's label_prefix
            label_name = f"{account.get('label_prefix', 'Scout')}/{classification['category'].title()}"
            applied = await gmail_service.apply_label(user_id, account, raw["id"], label_name)
            if applied:
                await email_ref(user_id, account_id, raw["id"])\
                    .update({"labels_applied": [label_name]})

            # Send Telegram alert if above threshold
            threshold = settings.get("alert_threshold", 85)
            if (settings.get("alerts_enabled") and
                    classification["priority"] >= threshold):
                sent = await alerter.send_alert(settings, email_data, account)
                if sent:
                    await email_ref(user_id, account_id, raw["id"])\
                        .update({"alert_sent": True})
                    alerts_sent += 1

        log_data["emails_new"] = len(new_emails)
        log_data["alerts_sent"] = alerts_sent

        # Update account's last_scanned_at
        await account_ref(user_id, account_id).update(
            {"last_scanned_at": datetime.now(timezone.utc)})

    except Exception as e:
        logger.error(f"Scan failed [{user_id}/{account_id}]: {e}")
        log_data["errors"].append(str(e))
    finally:
        try:
            log_data["ended_at"] = datetime.now(timezone.utc)
            log_data["duration_seconds"] = (
                log_data["ended_at"] - log_data["started_at"]).total_seconds()
            await log_doc.update(log_data)
        except Exception as log_err:
            logger.error(f"Failed to update scan log: {log_err}")
