from pydantic_settings import BaseSettings
from typing import Optional


class Settings(BaseSettings):
    APP_NAME: str = "EcoQuest API"
    APP_VERSION: str = "1.0.0"
    DEBUG: bool = True

    DATABASE_URL: str = "sqlite+aiosqlite:///./ecoquest.db"

    SECRET_KEY: str = "change-me-in-production-super-secret-key"
    ALGORITHM: str = "HS256"
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 60 * 24 * 7  # 7 дней

    SEASON_NAME: str = "2024 Q4"
    SEASON_DAYS_LEFT: int = 47

    class Config:
        env_file = ".env"
        case_sensitive = True


settings = Settings()
