import os
from pydantic_settings import BaseSettings, SettingsConfigDict
from pydantic import SecretStr, Field
from google.cloud import secretmanager
from loguru import logger

class Settings(BaseSettings):
    app_secret_key: SecretStr = Field(default=SecretStr("placeholder-for-dev"))
    app_env: str = "development"
    allowed_origins: str = "http://localhost:5173"
    
    gcp_project_id: str = ""
    google_application_credentials: str | None = None
    
    google_client_id: str = ""
    google_client_secret: SecretStr = Field(default=SecretStr(""))
    google_redirect_uri: str = "http://localhost:8000/auth/callback"
    
    token_encryption_key: SecretStr = Field(default=SecretStr(""))
    
    gemini_api_key: SecretStr = Field(default=SecretStr(""))
    gemini_model: str = "gemini-2.5-flash"
    
    telegram_bot_token: SecretStr | None = None
    telegram_chat_id: str | None = None
    
    rate_limit_default: str = "60/minute"
    rate_limit_auth: str = "10/minute"
    rate_limit_scan: str = "5/minute"
    
    cloud_scheduler_secret: SecretStr = Field(default=SecretStr(""))

    model_config = SettingsConfigDict(env_file=".env", env_file_encoding="utf-8", extra="ignore")

def get_secret(project_id: str, name: str) -> str:
    """Load secret from GCP Secret Manager."""
    try:
        client = secretmanager.SecretManagerServiceClient()
        path = f"projects/{project_id}/secrets/{name}/versions/latest"
        response = client.access_secret_version(name=path)
        return response.payload.data.decode("UTF-8")
    except Exception as e:
        logger.error(f"Failed to load secret {name} from Secret Manager: {e}")
        return ""

# Initialize settings
settings = Settings()

# If in production, override secrets from Secret Manager
if settings.app_env == "production" and settings.gcp_project_id:
    logger.info("Production environment detected. Loading secrets from Secret Manager...")
    settings.app_secret_key = SecretStr(get_secret(settings.gcp_project_id, "scout-app-secret-key"))
    settings.google_client_secret = SecretStr(get_secret(settings.gcp_project_id, "scout-google-client-secret"))
    settings.token_encryption_key = SecretStr(get_secret(settings.gcp_project_id, "scout-token-encryption-key"))
    settings.gemini_api_key = SecretStr(get_secret(settings.gcp_project_id, "scout-gemini-api-key"))
    settings.cloud_scheduler_secret = SecretStr(get_secret(settings.gcp_project_id, "scout-cloud-scheduler-secret"))
