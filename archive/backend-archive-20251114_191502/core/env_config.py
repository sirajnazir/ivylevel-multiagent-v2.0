"""
Centralized Environment Configuration - Single Source of Truth
================================================================

CRITICAL: This is the ONLY place where environment variables should be loaded.
All other modules MUST import from this file, NEVER call load_dotenv() directly.

Usage:
    from core.env_config import ANTHROPIC_API_KEY, DATABASE_URL

DO NOT DO THIS:
    import os
    from dotenv import load_dotenv
    load_dotenv()
    api_key = os.getenv("ANTHROPIC_API_KEY")  # ❌ WRONG
"""

import os
from pathlib import Path
from dotenv import load_dotenv
import logging

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Load environment variables from backend/.env
# This finds the .env file relative to this module's location
ENV_FILE = Path(__file__).parent.parent / '.env'

if ENV_FILE.exists():
    load_dotenv(dotenv_path=ENV_FILE)
    logger.info(f"✓ Environment variables loaded from {ENV_FILE}")
else:
    logger.warning(f"⚠️  .env file not found at {ENV_FILE}")

# ==============================================================================
# REQUIRED ENVIRONMENT VARIABLES
# ==============================================================================

def _get_required_env(key: str) -> str:
    """Get required environment variable or raise error"""
    value = os.getenv(key)
    if not value:
        raise ValueError(
            f"❌ CRITICAL: {key} not found in environment variables.\n"
            f"   Please check {ENV_FILE} and ensure {key} is set."
        )
    return value

def _get_optional_env(key: str, default: str = "") -> str:
    """Get optional environment variable with default"""
    return os.getenv(key, default)

# ==============================================================================
# API KEYS & CREDENTIALS
# ==============================================================================

# Anthropic API Key (REQUIRED)
ANTHROPIC_API_KEY = _get_required_env("ANTHROPIC_API_KEY")

# Validate Anthropic API Key format
if not ANTHROPIC_API_KEY.startswith("sk-ant-"):
    raise ValueError(
        f"❌ CRITICAL: ANTHROPIC_API_KEY has invalid format.\n"
        f"   Expected: sk-ant-...\n"
        f"   Got: {ANTHROPIC_API_KEY[:10]}...\n"
        f"   Please check {ENV_FILE}"
    )

logger.info(f"✓ Anthropic API key validated: {ANTHROPIC_API_KEY[:15]}... (length: {len(ANTHROPIC_API_KEY)})")

# ==============================================================================
# DATABASE CONFIGURATION
# ==============================================================================

DATABASE_URL = _get_required_env("DATABASE_URL")
logger.info(f"✓ Database URL loaded: {DATABASE_URL.split('@')[0]}@...")

# ==============================================================================
# REDIS CONFIGURATION (Optional)
# ==============================================================================

REDIS_URL = _get_optional_env("REDIS_URL", "redis://localhost:6379")
REDIS_PASSWORD = _get_optional_env("REDIS_PASSWORD", "")

# ==============================================================================
# PINECONE CONFIGURATION (Optional)
# ==============================================================================

PINECONE_API_KEY = _get_optional_env("PINECONE_API_KEY", "")
PINECONE_ENVIRONMENT = _get_optional_env("PINECONE_ENVIRONMENT", "")

# ==============================================================================
# APPLICATION SETTINGS
# ==============================================================================

ENVIRONMENT = _get_optional_env("ENVIRONMENT", "development")
DEBUG = _get_optional_env("DEBUG", "true").lower() == "true"
LOG_LEVEL = _get_optional_env("LOG_LEVEL", "INFO")

# JWT Settings
JWT_SECRET_KEY = _get_required_env("JWT_SECRET_KEY")
JWT_ALGORITHM = _get_optional_env("JWT_ALGORITHM", "HS256")
ACCESS_TOKEN_EXPIRE_MINUTES = int(_get_optional_env("ACCESS_TOKEN_EXPIRE_MINUTES", "30"))
REFRESH_TOKEN_EXPIRE_DAYS = int(_get_optional_env("REFRESH_TOKEN_EXPIRE_DAYS", "7"))

# ==============================================================================
# FEATURE FLAGS
# ==============================================================================

ENABLE_TRACING = _get_optional_env("ENABLE_TRACING", "true").lower() == "true"
ENABLE_MFA = _get_optional_env("ENABLE_MFA", "false").lower() == "true"

# ==============================================================================
# VALIDATION SUMMARY
# ==============================================================================

logger.info("=" * 60)
logger.info("Environment Configuration Loaded Successfully")
logger.info("=" * 60)
logger.info(f"Environment: {ENVIRONMENT}")
logger.info(f"Debug Mode: {DEBUG}")
logger.info(f"Log Level: {LOG_LEVEL}")
logger.info(f"Tracing Enabled: {ENABLE_TRACING}")
logger.info(f"MFA Enabled: {ENABLE_MFA}")
logger.info("=" * 60)

# ==============================================================================
# EXPORT ALL VARIABLES
# ==============================================================================

__all__ = [
    # API Keys
    'ANTHROPIC_API_KEY',

    # Database
    'DATABASE_URL',

    # Redis
    'REDIS_URL',
    'REDIS_PASSWORD',

    # Pinecone
    'PINECONE_API_KEY',
    'PINECONE_ENVIRONMENT',

    # Application
    'ENVIRONMENT',
    'DEBUG',
    'LOG_LEVEL',

    # JWT
    'JWT_SECRET_KEY',
    'JWT_ALGORITHM',
    'ACCESS_TOKEN_EXPIRE_MINUTES',
    'REFRESH_TOKEN_EXPIRE_DAYS',

    # Feature Flags
    'ENABLE_TRACING',
    'ENABLE_MFA',
]
