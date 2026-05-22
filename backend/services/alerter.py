import httpx
from loguru import logger
from backend.config import settings

from backend.services.token_crypto import decrypt_token

async def send_alert(settings_doc: dict, email_data: dict, account: dict) -> bool:
    """
    Sends a Telegram alert for an urgent email.
    """
    encrypted_token = settings_doc.get("telegram_token_encrypted")
    chat_id = settings_doc.get("telegram_chat_id")

    if not encrypted_token or not chat_id:
        logger.warning("Telegram alert skipped: missing credentials.")
        return False
    
    try:
        bot_token = decrypt_token(encrypted_token)
    except Exception as e:
        logger.error(f"Failed to decrypt Telegram token: {e}")
        return False

    thread_id = email_data.get("thread_id", "")
    message_url = f"https://mail.google.com/mail/u/0/#inbox/{thread_id}"
    
    text = (
        f"👀 Scout found something urgent\n\n"
        f"From: {email_data.get('sender_name')} ({email_data.get('sender_email')})\n"
        f"Subject: {email_data.get('subject')}\n"
        f"Score: {email_data.get('priority_score')} / 100  ·  {email_data.get('category').title()}\n\n"
        f"→ {message_url}"
    )

    # Truncate to Telegram's limit (4096 characters)
    text = text[:4096]

    try:
        async with httpx.AsyncClient() as client:
            response = await client.post(
                f"https://api.telegram.org/bot{bot_token}/sendMessage",
                json={
                    "chat_id": chat_id,
                    "text": text,
                    "parse_mode": None
                },
                timeout=10.0
            )
            response.raise_for_status()
            logger.info(f"Telegram alert sent for email {email_data.get('id')}")
            return True
    except Exception as e:
        logger.error(f"Failed to send Telegram alert: {e}")
        return False
