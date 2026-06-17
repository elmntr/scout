import base64
import json
import re
from datetime import datetime, timezone
from google.oauth2.credentials import Credentials
from googleapiclient.discovery import build
from google.auth.transport.requests import Request
from loguru import logger

from ..config import settings
from ..services.token_crypto import decrypt_token, encrypt_token
from ..firestore import account_ref

# Simple in-memory cache for label names -> IDs per account
# Format: { account_id: { label_name: label_id } }
LABEL_CACHE = {}

def get_credentials(user_id: str, account: dict) -> Credentials:
    """Build google-auth Credentials, refreshing if expired and saving back to Firestore."""
    encrypted_token = account.get("gmail_token_encrypted")
    if not encrypted_token:
        raise ValueError(f"No token found for account {account.get('gmail_email')}")
    
    token_data = json.loads(decrypt_token(encrypted_token))
    
    creds = Credentials(
        token=token_data.get("token"),
        refresh_token=token_data.get("refresh_token"),
        token_uri=token_data.get("token_uri"),
        client_id=token_data.get("client_id"),
        client_secret=token_data.get("client_secret"),
        scopes=token_data.get("scopes")
    )
    
    if creds.expired and creds.refresh_token:
        logger.info(f"Refreshing Gmail token for {account.get('gmail_email')}...")
        creds.refresh(Request())
        
        # Save refreshed token back to Firestore
        new_token_data = {
            "token": creds.token,
            "refresh_token": creds.refresh_token,
            "token_uri": creds.token_uri,
            "client_id": creds.client_id,
            "client_secret": creds.client_secret,
            "scopes": creds.scopes,
        }
        new_encrypted = encrypt_token(json.dumps(new_token_data))
        
        # We need an async firestore client to update, 
        # but this helper is called from async contexts usually.
        # However, updating the account doc here is a side-effect.
        # For simplicity in this service, we expect the caller to handle persistence 
        # IF we return refreshed creds. Actually, let's just make this helper 
        # NOT handle persistence and let the caller do it if creds.expired was true.
        # OR better: make this a class that can handle its own state.
        
        # Correction: I'll return the refreshed token string if it changed.
        return creds, new_encrypted
    
    return creds, None

def _get_body(payload):
    """Recursively extract and decode email body."""
    body = ""
    if 'parts' in payload:
        # Multipart email - walk parts
        # Order of preference: text/plain, then text/html
        parts = payload['parts']
        # Try text/plain first
        for part in parts:
            if part['mimeType'] == 'text/plain':
                data = part['body'].get('data')
                if data:
                    body += base64.urlsafe_b64decode(data).decode("utf-8", errors="replace")
                break
        else:
            # If no text/plain, try text/html and strip tags
            for part in parts:
                if part['mimeType'] == 'text/html':
                    data = part['body'].get('data')
                    if data:
                        html = base64.urlsafe_b64decode(data).decode("utf-8", errors="replace")
                        body += re.sub(r"<[^>]+>", "", html)
                    break
                elif 'parts' in part:
                    # Nested parts
                    body += _get_body(part)
    else:
        # Single part email
        data = payload['body'].get('data')
        if data:
            raw_body = base64.urlsafe_b64decode(data).decode("utf-8", errors="replace")
            if payload['mimeType'] == 'text/html':
                body = re.sub(r"<[^>]+>", "", raw_body)
            else:
                body = raw_body
                
    return body.strip()

async def fetch_recent_emails(user_id: str, account: dict, max_results=20):
    """Fetch recent emails from Gmail and format them into Scout Email docs."""
    creds, refreshed_token = get_credentials(user_id, account)
    if refreshed_token:
        # Update Firestore if token was refreshed
        await account_ref(user_id, account["account_id"]).update({"gmail_token_encrypted": refreshed_token})
    
    service = build('gmail', 'v1', credentials=creds)
    
    # 1. List recent messages
    results = service.users().messages().list(userId='me', maxResults=max_results).execute()
    messages = results.get('messages', [])
    
    scout_emails = []
    
    for msg in messages:
        # 2. Get full message details
        m = service.users().messages().get(userId='me', id=msg['id'], format='full').execute()
        
        headers = m['payload']['headers']
        subject = next((h['value'] for h in headers if h['name'].lower() == 'subject'), "(No Subject)")
        sender = next((h['value'] for h in headers if h['name'].lower() == 'from'), "")
        date_str = next((h['value'] for h in headers if h['name'].lower() == 'date'), "")
        
        # Parse sender name and email
        sender_name = sender
        sender_email = ""
        match = re.search(r'(.*)<(.*)>', sender)
        if match:
            sender_name = match.group(1).strip().strip('"')
            sender_email = match.group(2).strip()
        else:
            sender_email = sender.strip()

        # Received at (Timestamp)
        # Gmail provides internalDate as ms since epoch
        received_at = datetime.fromtimestamp(int(m['internalDate']) / 1000, tz=timezone.utc)
        
        # Snippet (auto-provided by Gmail)
        snippet = m.get('snippet', "")
        
        # Decode body preview (first 500 chars)
        body_preview = _get_body(m['payload'])[:500]
        
        # is_read status
        is_read = 'UNREAD' not in m.get('labelIds', [])
        
        scout_emails.append({
            "id": m['id'],
            "thread_id": m['threadId'],
            "subject": subject,
            "sender_name": sender_name,
            "sender_email": sender_email,
            "received_at": received_at,
            "snippet": snippet,
            "body_preview": body_preview,
            "is_read": is_read,
        })
        
    return scout_emails

async def apply_label(user_id: str, account: dict, message_id: str, label_name: str):
    """Apply a Gmail label to a message. Create label if missing."""
    creds, refreshed_token = get_credentials(user_id, account)
    if refreshed_token:
        await account_ref(user_id, account["account_id"]).update({"gmail_token_encrypted": refreshed_token})
        
    service = build('gmail', 'v1', credentials=creds)
    account_id = account["account_id"]
    
    # Initialize cache for this account if missing
    if account_id not in LABEL_CACHE:
        results = service.users().labels().list(userId='me').execute()
        LABEL_CACHE[account_id] = {l['name']: l['id'] for l in results.get('labels', [])}
        
    # Get or create label ID
    label_id = LABEL_CACHE[account_id].get(label_name)
    
    if not label_id:
        logger.info(f"Creating missing Gmail label: {label_name}")
        try:
            new_label = service.users().labels().create(
                userId='me', 
                body={'name': label_name, 'labelListVisibility': 'labelShow', 'messageListVisibility': 'show'}
            ).execute()
            label_id = new_label['id']
            LABEL_CACHE[account_id][label_name] = label_id
        except Exception as e:
            logger.error(f"Failed to create label {label_name}: {e}")
            return False
            
    # Apply label
    try:
        service.users().messages().modify(
            userId='me',
            id=message_id,
            body={'addLabelIds': [label_id]}
        ).execute()
        return True
    except Exception as e:
        logger.error(f"Failed to apply label {label_name} to message {message_id}: {e}")
        return False
