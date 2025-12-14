# orchestrator/core/config.py

from functools import lru_cache

from pydantic import AnyHttpUrl
from pydantic_settings import BaseSettings



class Settings(BaseSettings):
    # Mock GSP server base URL
    GSP_BASE_URL: AnyHttpUrl = "http://localhost:8000"

    # Default GST account details (for sandbox)
    GST_EMAIL: str = "dev@example.com"
    GST_USERNAME: str = "GAURGSTUSER"
    GST_STATE_CD: str = "06"
    GST_IP_ADDRESS: str = "127.0.0.1"
    GST_CLIENT_ID: str = "dummy-client"
    GST_CLIENT_SECRET: str = "dummy-secret"

    SUMMARY_DIR: str = "gstr1-summaries"

    class Config:
        env_file = ".env"
        env_file_encoding = "utf-8"


@lru_cache
def get_settings() -> Settings:
    # singleton style: same Settings instance reuse
    return Settings()
