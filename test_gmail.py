import asyncio
import json
from backend.firestore import db
from backend.services.gmail import fetch_recent_emails
from loguru import logger

async def test_gmail_fetch():
    # 1. Get first user
    users = db.collection("users").limit(1).stream()
    user = None
    async for u in users:
        user = u
        break
    
    if not user:
        logger.error("No users found in Firestore. Please log in first.")
        return

    user_id = user.id
    logger.info(f"Testing for user: {user_id}")

    # 2. Get first account for this user
    accounts = db.collection("users").document(user_id).collection("accounts").limit(1).stream()
    account = None
    async for a in accounts:
        account = a.to_dict()
        break
    
    if not account:
        logger.error(f"No accounts found for user {user_id}")
        return

    logger.info(f"Fetching emails for: {account['gmail_email']}")

    # 3. Fetch emails
    try:
        emails = await fetch_recent_emails(user_id, account, max_results=5)
        logger.success(f"Successfully fetched {len(emails)} emails")
        
        for e in emails:
            print("-" * 50)
            print(f"Subject: {e['subject']}")
            print(f"From:    {e['sender_name']} <{e['sender_email']}>")
            print(f"Date:    {e['received_at']}")
            print(f"Read:    {e['is_read']}")
            print(f"Snippet: {e['snippet']}")
            print(f"Body:    {e['body_preview'][:100]}...")
            
    except Exception as ex:
        logger.error(f"Gmail fetch failed: {ex}")

if __name__ == "__main__":
    asyncio.run(test_gmail_fetch())
