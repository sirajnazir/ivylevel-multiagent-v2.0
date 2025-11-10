"""
API Dependencies

Common dependencies for API routes including database sessions.
"""

from typing import Generator
from sqlalchemy.orm import Session
import logging

# Handle both relative and absolute imports
try:
    from database.session import SessionLocal
except ImportError:
    try:
        from backend.database.session import SessionLocal
    except ImportError:
        # Fallback: create a mock SessionLocal for development
        SessionLocal = None


logger = logging.getLogger(__name__)


def get_db_session() -> Generator[Session, None, None]:
    """
    Get database session dependency for FastAPI routes

    Yields:
        Database session

    Usage:
        @router.get("/endpoint")
        async def endpoint(db: Session = Depends(get_db_session)):
            # Use db here
    """
    if SessionLocal is None:
        logger.warning("SessionLocal not available - returning None for db_session")
        yield None
        return

    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()
