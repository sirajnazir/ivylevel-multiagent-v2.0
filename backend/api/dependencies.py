"""
API Dependencies

Provides dependency injection for FastAPI endpoints including
database sessions, authentication, and authorization.
"""

from typing import Generator, Optional
from fastapi import Depends, HTTPException, status
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from sqlalchemy.orm import Session
from jose import jwt, JWTError
import logging

# Import database session
try:
    from database.session import get_db
except ImportError:
    from database.session import SessionLocal

    def get_db() -> Generator[Session, None, None]:
        """Get database session"""
        db = SessionLocal()
        try:
            yield db
        finally:
            db.close()

# Import config
try:
    from core.config import settings
except ImportError:
    # Fallback settings for development
    class Settings:
        SECRET_KEY = "dev-secret-key-change-in-production"
        ALGORITHM = "HS256"
    settings = Settings()

# Import models
try:
    from models.user import User
except ImportError:
    User = None


logger = logging.getLogger(__name__)
security = HTTPBearer(auto_error=False)


def get_db_session():
    """
    Dependency for getting database session.

    Usage:
        @app.get("/users")
        async def get_users(db: Session = Depends(get_db_session)):
            return db.query(User).all()
    """
    # get_db() is a generator, so we need to iterate it
    db_generator = get_db()
    try:
        db = next(db_generator)
        yield db
    finally:
        try:
            next(db_generator)
        except StopIteration:
            pass


async def get_current_user(
    credentials: Optional[HTTPAuthorizationCredentials] = Depends(security),
    db: Session = Depends(get_db_session)
) -> Optional[User]:
    """
    Get current authenticated user from JWT token.

    Usage:
        @app.get("/me")
        async def get_me(user: User = Depends(get_current_user)):
            return user
    """
    if not credentials:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Not authenticated"
        )

    token = credentials.credentials

    try:
        # Decode JWT token
        payload = jwt.decode(
            token,
            settings.SECRET_KEY,
            algorithms=[settings.ALGORITHM]
        )

        email: str = payload.get("email")
        if email is None:
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Invalid authentication credentials"
            )

        # Get user from database
        if User is None:
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail="User model not configured"
            )

        user = db.query(User).filter(User.email == email).first()
        if user is None:
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="User not found"
            )

        if not user.is_active:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="Inactive user"
            )

        return user

    except JWTError:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid authentication credentials"
        )


async def get_current_active_user(
    current_user: User = Depends(get_current_user)
) -> User:
    """
    Get current active user (requires authentication).

    Usage:
        @app.get("/protected")
        async def protected_route(user: User = Depends(get_current_active_user)):
            return {"message": f"Hello {user.email}"}
    """
    if not current_user.is_active:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Inactive user"
        )
    return current_user


def require_role(required_role: str):
    """
    Dependency factory for role-based access control.

    Usage:
        @app.get("/admin")
        async def admin_only(user: User = Depends(require_role("admin"))):
            return {"message": "Admin access granted"}
    """
    async def role_checker(
        current_user: User = Depends(get_current_active_user)
    ) -> User:
        if current_user.role != required_role:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail=f"Access denied. Required role: {required_role}"
            )
        return current_user

    return role_checker


# Convenience dependencies for common roles
async def require_admin(user: User = Depends(require_role("admin"))) -> User:
    """Require admin role"""
    return user


async def require_coach(user: User = Depends(require_role("coach"))) -> User:
    """Require coach role"""
    return user


async def require_student(user: User = Depends(require_role("student"))) -> User:
    """Require student role"""
    return user
