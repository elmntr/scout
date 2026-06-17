import json
import uuid
from datetime import datetime, timezone
from fastapi import APIRouter, Depends, HTTPException, Response, Request
from fastapi.responses import RedirectResponse
from google_auth_oauthlib.flow import Flow
from google.oauth2 import id_token
from google.auth.transport import requests as google_requests

from ..config import settings
from ..firestore import user_ref, account_ref, db
from ..services.token_crypto import encrypt_token
from ..dependencies import get_current_user, limiter
from ..schemas.account import AccountResponse, AccountUpdate

router = APIRouter(prefix="/accounts", tags=["accounts"])

# Re-use SCOPES and get_flow logic from auth.py or move to a service
from .auth import SCOPES, get_flow

@router.get("", response_model=list[AccountResponse])
@limiter.limit("60/minute")
async def list_accounts(request: Request, current_user: dict = Depends(get_current_user)):
    """List all connected Gmail accounts for the user."""
    user_id = current_user["user_id"]
    accounts_stream = db.collection("users").document(user_id).collection("accounts").stream()
    
    accounts = []
    async for acc in accounts_stream:
        accounts.append(acc.to_dict())
    
    return accounts

@router.get("/connect")
@router.post("/connect")
@limiter.limit("10/minute")
async def connect_account(request: Request, current_user: dict = Depends(get_current_user)):
    """Initiate OAuth flow to connect an additional Gmail account."""
    user_id = current_user["user_id"]
    
    # Use a specific redirect URI for additional account connection
    # Ensure this is also added in Google Cloud Console
    redirect_uri = settings.google_redirect_uri.replace("/auth/callback", "/accounts/connect/callback")
    
    flow = get_flow(redirect_uri=redirect_uri)
    authorization_url, state = flow.authorization_url(
        access_type="offline",
        include_granted_scopes="true",
        prompt="consent"
    )
    
    # Store state and user_id in the session
    request.session["oauth_state"] = state
    request.session["connect_user_id"] = user_id
    if hasattr(flow, "code_verifier"):
        request.session["oauth_code_verifier"] = flow.code_verifier
        
    if request.method == "GET":
        return RedirectResponse(authorization_url)
        
    return {"authorization_url": authorization_url}

@router.get("/connect/callback")
@limiter.limit("10/minute")
async def connect_callback(request: Request, code: str, state: str = None):
    """Handle OAuth callback for additional account connection."""
    if state != request.session.get("oauth_state"):
        raise HTTPException(status_code=400, detail="Invalid OAuth state")
    
    user_id = request.session.get("connect_user_id")
    if not user_id:
        raise HTTPException(status_code=400, detail="Session expired or invalid user context")

    redirect_uri = settings.google_redirect_uri.replace("/auth/callback", "/accounts/connect/callback")
    flow = get_flow(redirect_uri=redirect_uri)
    
    if "oauth_code_verifier" in request.session:
        flow.code_verifier = request.session.get("oauth_code_verifier")

    try:
        flow.fetch_token(code=code)
    except Exception as e:
        raise HTTPException(status_code=400, detail=f"Failed to fetch token: {str(e)}")

    credentials = flow.credentials
    
    # Verify ID token to get Gmail email
    try:
        id_info = id_token.verify_oauth2_token(
            credentials.id_token, google_requests.Request(), settings.google_client_id
        )
        gmail_email = id_info.get("email")
    except Exception as e:
        raise HTTPException(status_code=400, detail=f"Failed to verify ID token: {str(e)}")

    token_json = json.dumps({
        "token": credentials.token,
        "refresh_token": credentials.refresh_token,
        "token_uri": credentials.token_uri,
        "client_id": credentials.client_id,
        "client_secret": credentials.client_secret,
        "scopes": credentials.scopes,
    })
    encrypted_token = encrypt_token(token_json)

    # Check if this Gmail is already connected by this user
    accounts_query = db.collection("users").document(user_id).collection("accounts").where("gmail_email", "==", gmail_email).limit(1).stream()
    existing_account = None
    async for acc in accounts_query:
        existing_account = acc
        break

    now = datetime.now(timezone.utc)
    if not existing_account:
        account_id = str(uuid.uuid4())
        account_data = {
            "account_id": account_id,
            "gmail_email": gmail_email,
            "gmail_token_encrypted": encrypted_token,
            "display_name": f"Account {gmail_email.split('@')[0]}",
            "color": "#6366F1", # Default secondary color (Indigo)
            "scan_interval_min": 5,
            "paused": False,
            "connected_at": now,
            "last_scanned_at": None,
            "label_prefix": "Scout",
        }
        await account_ref(user_id, account_id).set(account_data)
    else:
        await existing_account.reference.update({"gmail_token_encrypted": encrypted_token})

    # Clean up session
    request.session.pop("oauth_state", None)
    request.session.pop("oauth_code_verifier", None)
    request.session.pop("connect_user_id", None)

    return RedirectResponse(url="/settings?tab=accounts")

@router.patch("/{account_id}", response_model=AccountResponse)
@limiter.limit("60/minute")
async def update_account(request: Request, account_id: str, data: AccountUpdate, current_user: dict = Depends(get_current_user)):
    """Update account settings."""
    user_id = current_user["user_id"]
    acc_ref = account_ref(user_id, account_id)
    doc = await acc_ref.get()
    
    if not doc.exists:
        raise HTTPException(status_code=404, detail="Account not found")
    
    update_data = data.model_dump(exclude_unset=True)
    if update_data:
        await acc_ref.update(update_data)
    
    updated_doc = await acc_ref.get()
    return updated_doc.to_dict()

@router.delete("/{account_id}")
@limiter.limit("10/minute")
async def delete_account(request: Request, account_id: str, current_user: dict = Depends(get_current_user)):
    """Disconnect account and delete all associated data."""
    user_id = current_user["user_id"]
    acc_ref = account_ref(user_id, account_id)
    doc = await acc_ref.get()
    
    if not doc.exists:
        raise HTTPException(status_code=404, detail="Account not found")

    # Recursive delete for Firestore (simplified for now: delete subcollections)
    # In a production app, we'd use a more robust recursive delete or a background task
    async def delete_collection(coll_ref, batch_size=100):
        docs = coll_ref.limit(batch_size).stream()
        deleted = 0
        async for d in docs:
            await d.reference.delete()
            deleted += 1
        if deleted >= batch_size:
            return await delete_collection(coll_ref, batch_size)

    # Delete subcollections
    await delete_collection(acc_ref.collection("emails"))
    await delete_collection(acc_ref.collection("rules"))
    await delete_collection(acc_ref.collection("scan_logs"))

    # Delete the account document itself
    await acc_ref.delete()
    
    return {"message": "Account disconnected and data deleted"}
