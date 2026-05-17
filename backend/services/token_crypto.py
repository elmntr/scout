from cryptography.fernet import Fernet
from ..config import settings

def _get_fernet():
    key = settings.token_encryption_key.get_secret_value()
    if not key:
        raise ValueError("TOKEN_ENCRYPTION_KEY is not set")
    return Fernet(key.encode())

def encrypt_token(token_json: str) -> str:
    """Encrypt OAuth token JSON using Fernet."""
    f = _get_fernet()
    return f.encrypt(token_json.encode()).decode()

def decrypt_token(encrypted_token: str) -> str:
    """Decrypt Fernet-encrypted OAuth token JSON."""
    f = _get_fernet()
    return f.decrypt(encrypted_token.encode()).decode()
