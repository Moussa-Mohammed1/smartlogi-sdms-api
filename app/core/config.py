from functools import lru_cache
from pydantic_settings import BaseSettings, SettingsConfigDict

class Settings(BaseSettings):
    APP_NAME: str = "Smartlogi"
    DEBUG: bool = True
    DATABASE_URL: str
    CHATBOT_API_URL: str = "http://localhost:11434/v1"
    CHATBOT_MODEL: str = "hf.co/Moussa-Mohammed/qwen2.5-1.5b-customer-support-lora-gguf"
    CHATBOT_API_KEY: str = "ollama"
    CHATBOT_TIMEOUT: float = 60.0

    model_config= SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        case_sensitive=True,
        extra="ignore",
    )

@lru_cache
def get_settings()-> Settings:
    return Settings()

settings = get_settings()
