from fastapi import Request, HTTPException, status
from jose import jwt, JWTError
from .config import settings
from datetime import datetime, timezone

from slowapi import Limiter
from slowapi.util import get_remote_address

limiter = Limiter(key_func=get_remote_address)

def create_access_token(data: dict):
    """Create a signed JWT session token."""
    to_encode = data.copy()
    expire = datetime.now(timezone.utc).timestamp() + (24 * 60 * 60) # 24 hours
    to_encode.update({"exp": expire, "iat": datetime.now(timezone.utc).timestamp()})
    encoded_jwt = jwt.encode(to_encode, settings.app_secret_key.get_secret_value(), algorithm="HS256")
    return encoded_jwt

async def get_current_user(request: Request):
    """Dependency to validate the session cookie and return the user identity."""
    token = request.cookies.get("scout_session")
    if not token:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Not authenticated",
            headers={"WWW-Authenticate": "Cookie"},
        )
    try:
        payload = jwt.decode(
            token, 
            settings.app_secret_key.get_secret_value(), 
            algorithms=["HS256"]
        )
        user_id: str = payload.get("sub")
        if user_id is None:
            raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Invalid token")
        return {"user_id": user_id}
    except JWTError:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Invalid token or expired")
