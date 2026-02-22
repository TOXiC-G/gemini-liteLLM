from pydantic_settings import BaseSettings, SettingsConfigDict
from pydantic import field_validator
from typing import List, Optional, Union

class Settings(BaseSettings):
    # Proxy authentication
    # Using Union[str, List[str]] to handle different env var formats
    PROXY_API_KEYS: Union[str, List[str]] = ["default-key"]
    
    @field_validator("PROXY_API_KEYS", mode="before")
    @classmethod
    def parse_api_keys(cls, v):
        if isinstance(v, str):
            # Split by comma and strip whitespace
            return [k.strip() for k in v.split(",") if k.strip()]
        return v
    
    # Gemini credentials (Optional if using browser-cookie3)
    GEMINI_SECURE_1PSID: Optional[str] = None
    GEMINI_SECURE_1PSIDTS: Optional[str] = None
    
    # Network configuration
    GEMINI_PROXY: Optional[str] = None
    CLIENT_TIMEOUT: int = 60
    MAX_RETRIES: int = 3
    
    # Application configuration
    LOG_LEVEL: str = "INFO"
    APP_NAME: str = "gemini-liteLLM"
    
    # Path to manually provided cookies file
    COOKIES_FILE_PATH: Optional[str] = "cookies.txt"
    
    model_config = SettingsConfigDict(env_file=".env", env_file_encoding="utf-8", extra="ignore")

settings = Settings()
