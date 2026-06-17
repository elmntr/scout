import json
import uuid
from datetime import datetime, timezone
from fastapi import APIRouter, Depends, HTTPException, Response, Request
from fastapi.responses import RedirectResponse
from google_auth_oauthlib.flow import Flow
from google.oauth2 import id_token
from google.auth.transport import requests

from ..config import settings
from ..firestore import user_ref, account_ref, settings_ref, db
from ..services.token_crypto import encrypt_token
from ..dependencies import create_access_token, get_current_user, limiter

router = APIRouter(prefix="/auth", tags=["auth"])

SCOPES = [
    "https://www.googleapis.com/auth/gmail.readonly",
    "https://www.googleapis.com/auth/gmail.labels",
    "https://www.googleapis.com/auth/gmail.modify",
    "openid",
    "https://www.googleapis.com/auth/userinfo.email",
]

def get_flow(redirect_uri: str = None):
    client_config = {
        "web": {
            "client_id": settings.google_client_id,
            "client_secret": settings.google_client_secret.get_secret_value(),
            "auth_uri": "https://accounts.google.com/o/oauth2/auth",
            "token_uri": "https://oauth2.googleapis.com/token",
        }
    }
    flow = Flow.from_client_config(
        client_config,
        scopes=SCOPES,
        redirect_uri=redirect_uri or settings.google_redirect_uri
    )
    return flow

@router.get("/login")
@limiter.limit(settings.rate_limit_auth)
async def login(request: Request):
    """Initiate Google OAuth2 login flow."""
    flow = get_flow()
    authorization_url, state = flow.authorization_url(
        access_type="offline",
        include_granted_scopes="true",
        prompt="consent"
    )
    request.session["oauth_state"] = state
    if hasattr(flow, "code_verifier"):
        request.session["oauth_code_verifier"] = flow.code_verifier
        
    return RedirectResponse(authorization_url)

@router.get("/callback")
@limiter.limit(settings.rate_limit_auth)
async def callback(request: Request, response: Response, code: str, state: str = None):
    """Handle Google OAuth2 callback."""
    if state != request.session.get("oauth_state"):
        raise HTTPException(status_code=400, detail="Invalid OAuth state")
    
    flow = get_flow()
    if "oauth_code_verifier" in request.session:
        flow.code_verifier = request.session.get("oauth_code_verifier")

    try:
        flow.fetch_token(code=code)
    except Exception as e:
        raise HTTPException(status_code=400, detail=f"Failed to fetch token: {str(e)}")
    
    request.session.pop("oauth_state", None)
    request.session.pop("oauth_code_verifier", None)

    credentials = flow.credentials
    
    # Verify ID token to get user email
    try:
        id_info = id_token.verify_oauth2_token(
            credentials.id_token, requests.Request(), settings.google_client_id
        )
        email = id_info.get("email")
        if not email:
            raise ValueError("Email not found in ID token")
    except Exception as e:
        raise HTTPException(status_code=400, detail=f"Failed to verify ID token: {str(e)}")

    # Use email as user_id for simplicity in single-user context, 
    # or generate a UUID if multi-user support is needed later.
    user_id = email
    
    # Encrypt the full token JSON
    token_json = json.dumps({
        "token": credentials.token,
        "refresh_token": credentials.refresh_token,
        "token_uri": credentials.token_uri,
        "client_id": credentials.client_id,
        "client_secret": credentials.client_secret,
        "scopes": credentials.scopes,
    })
    encrypted_token = encrypt_token(token_json)

    # 1. Create/Update User doc
    now = datetime.now(timezone.utc)
    user_data = {
        "email": email,
        "created_at": now,
        "last_login": now,
    }
    await user_ref(user_id).set(user_data, merge=True)

    # 2. Create first Account doc if it doesn't exist
    # Check if this Gmail is already connected
    accounts_query = db.collection("users").document(user_id).collection("accounts").where("gmail_email", "==", email).limit(1).stream()
    existing_account = None
    async for acc in accounts_query:
        existing_account = acc
        break
    
    if not existing_account:
        account_id = str(uuid.uuid4())
        account_data = {
            "account_id": account_id,
            "gmail_email": email,
            "gmail_token_encrypted": encrypted_token,
            "display_name": "Primary",
            "color": "#FF5C2E", # Scout Accent
            "scan_interval_min": 5,
            "paused": False,
            "connected_at": now,
            "last_scanned_at": None,
            "label_prefix": "Scout",
        }
        await account_ref(user_id, account_id).set(account_data)
    else:
        # Update token for existing account
        await existing_account.reference.update({"gmail_token_encrypted": encrypted_token})

    # 3. Create Settings doc if it doesn't exist
    settings_doc = await settings_ref(user_id).get()
    if not settings_doc.exists:
        default_settings = {
            "telegram_token_encrypted": "",
            "telegram_chat_id": "",
            "alerts_enabled": False,
            "alert_threshold": 85,
            "updated_at": now,
        }
        await settings_ref(user_id).set(default_settings)

    # Issue session JWT
    session_token = create_access_token({"sub": user_id})
    
    # Redirect to dashboard (on frontend) with cookie
    frontend_url = settings.allowed_origins.split(",")[0]
    response = RedirectResponse(url=f"{frontend_url}/dashboard")
    response.set_cookie(
        key="scout_session",
        value=session_token,
        httponly=True,
        secure=settings.app_env == "production",
        samesite="lax" if settings.app_env == "development" else "strict",
        max_age=24 * 60 * 60 # 24h
    )
    return response

@router.post("/logout")
async def logout(response: Response):
    """Clear session cookie."""
    response.delete_cookie("scout_session")
    return {"message": "Logged out"}

@router.get("/me")
async def me(current_user: dict = Depends(get_current_user)):
    """Return current user info."""
    user_id = current_user["user_id"]
    doc = await user_ref(user_id).get()
    if not doc.exists:
        raise HTTPException(status_code=404, detail="User not found")
    
    user_data = doc.to_dict()
    # Count accounts
    accounts = db.collection("users").document(user_id).collection("accounts").stream()
    count = 0
    async for _ in accounts:
        count += 1
        
    return {
        "user_id": user_id,
        "email": user_data["email"],
        "account_count": count
    }
