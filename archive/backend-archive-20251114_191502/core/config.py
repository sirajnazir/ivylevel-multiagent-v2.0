"""
Application Configuration

DEPRECATED: This file is maintained for backward compatibility only.
All new code should import directly from core.env_config instead.

For example:
    from core.env_config import ANTHROPIC_API_KEY, DATABASE_URL

Instead of:
    from core.config import settings
    api_key = settings.ANTHROPIC_API_KEY
"""

from pydantic import BaseModel
from core.env_config import (
    ANTHROPIC_API_KEY,
    DATABASE_URL,
    REDIS_URL,
    PINECONE_API_KEY,
    PINECONE_ENVIRONMENT,
    ENVIRONMENT,
    DEBUG,
    LOG_LEVEL,
    JWT_SECRET_KEY,
    JWT_ALGORITHM,
    ACCESS_TOKEN_EXPIRE_MINUTES,
    REFRESH_TOKEN_EXPIRE_DAYS,
)


class Settings(BaseModel):
    """Application settings - uses centralized env_config"""

    # Application
    APP_NAME: str = "IvyLevel Multi-Agent Platform"
    VERSION: str = "1.0.0"
    ENVIRONMENT: str = ENVIRONMENT
    DEBUG: bool = DEBUG

    # Security
    SECRET_KEY: str = JWT_SECRET_KEY
    ALGORITHM: str = JWT_ALGORITHM
    ACCESS_TOKEN_EXPIRE_MINUTES: int = ACCESS_TOKEN_EXPIRE_MINUTES
    REFRESH_TOKEN_EXPIRE_DAYS: int = REFRESH_TOKEN_EXPIRE_DAYS

    # Database
    DATABASE_URL: str = DATABASE_URL

    # Anthropic API
    ANTHROPIC_API_KEY: str = ANTHROPIC_API_KEY

    # Redis (for hot memory)
    REDIS_URL: str = REDIS_URL

    # Pinecone (for cold memory)
    PINECONE_API_KEY: str = PINECONE_API_KEY
    PINECONE_ENVIRONMENT: str = PINECONE_ENVIRONMENT
    PINECONE_INDEX_NAME: str = "ivylevel-cold-memory"

    # CORS
    CORS_ORIGINS: list = ["http://localhost:3000", "http://localhost:3001"]

    # Logging
    LOG_LEVEL: str = LOG_LEVEL

    class Config:
        case_sensitive = True


# Create global settings instance
settings = Settings()
