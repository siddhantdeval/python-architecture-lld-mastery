from typing import Literal
from pydantic_settings import BaseSettings, SettingsConfigDict

class Settings(BaseSettings):
    model_config = SettingsConfigDict(
        env_file=".env.dev",
        env_file_encoding="utf-8",
        extra="ignore"
    )
    
    PROJECT_NAME: str = "TaskFlow API"
    ENVIRONMENT: Literal["dev", "test", "prod"] = "dev"
    DEBUG: bool = True
    
    # DB & Cache URLs
    DATABASE_URL: str = "postgresql+asyncpg://postgres:postgres@db:5432/taskflow"
    REDIS_URL: str = "redis://redis:6379/0"
    
    SECRET_KEY: str = "supersecretkeyhere"
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 15
    REFRESH_TOKEN_EXPIRE_DAYS: int = 7

settings = Settings()
