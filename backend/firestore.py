from google.cloud import firestore
from .config import settings

# Initialize Firestore Async Client
# In local dev, GOOGLE_APPLICATION_CREDENTIALS should be set in .env
# In prod, Cloud Run uses the service account identity.
db = firestore.AsyncClient(project=settings.gcp_project_id)

def user_ref(user_id: str):
    """Reference to a specific user document."""
    return db.collection("users").document(user_id)

def settings_ref(user_id: str):
    """Reference to the global settings document for a user."""
    return user_ref(user_id).collection("settings").document("settings")

def account_ref(user_id: str, account_id: str):
    """Reference to a specific Gmail account document for a user."""
    return user_ref(user_id).collection("accounts").document(account_id)

def email_ref(user_id: str, account_id: str, message_id: str):
    """Reference to a specific email document."""
    return account_ref(user_id, account_id).collection("emails").document(message_id)

def rule_ref(user_id: str, account_id: str, rule_id: str):
    """Reference to a specific rule document."""
    return account_ref(user_id, account_id).collection("rules").document(rule_id)

def log_ref(user_id: str, account_id: str, log_id: str):
    """Reference to a specific scan log document."""
    return account_ref(user_id, account_id).collection("scan_logs").document(log_id)
