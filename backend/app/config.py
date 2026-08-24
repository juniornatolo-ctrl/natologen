"""Application Configuration.

Manage environment variables and application settings.
"""

from typing import List

from pydantic_settings import BaseSettings


class Settings(BaseSettings):
    """Application settings from environment variables."""

    # Application
    APP_NAME: str = "NatoloGen"
    ENVIRONMENT: str = "development"  # development, staging, production
    DEBUG: bool = False
    VERSION: str = "1.0.0"

    # API Configuration
    API_PREFIX: str = "/api/v1"
    ALLOWED_HOSTS: List[str] = ["localhost", "127.0.0.1"]
    CORS_ORIGINS: List[str] = ["http://localhost:3000", "http://localhost:8000"]

    # Database
    DATABASE_URL: str = "postgresql://natologen_user:password@localhost:5432/natologen_db"
    DATABASE_ECHO: bool = False
    DATABASE_POOL_SIZE: int = 20
    DATABASE_MAX_OVERFLOW: int = 10

    # Redis
    REDIS_URL: str = "redis://localhost:6379/0"
    REDIS_CACHE_TTL: int = 3600  # 1 hour
    REDIS_SESSION_TTL: int = 86400  # 24 hours

    # JWT & Security
    SECRET_KEY: str = "your-secret-key-change-in-production"
    ALGORITHM: str = "HS256"
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 30
    REFRESH_TOKEN_EXPIRE_DAYS: int = 7

    # Encryption
    ENCRYPTION_KEY: str = "your-encryption-key-change-in-production"
    ENCRYPTION_ALGORITHM: str = "AES-256-GCM"

    # Logging
    LOG_LEVEL: str = "INFO"
    LOG_FORMAT: str = "json"  # json or text

    # Claude AI (optional)
    CLAUDE_API_KEY: str = ""
    ENABLE_AI_ASSISTANT: bool = False

    # Performance
    MAX_UPLOAD_SIZE: int = 50 * 1024 * 1024  # 50 MB
    REQUEST_TIMEOUT: int = 30  # seconds

    class Config:
        """Pydantic config."""

        env_file = ".env"
        case_sensitive = True


settings = Settings()
