"""
Authentication API Router

Provides JWT-based authentication with access/refresh tokens and MFA support.
"""

from fastapi import APIRouter, Depends, HTTPException, status
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from pydantic import BaseModel, EmailStr, Field
from typing import Optional, Dict, Any
from datetime import datetime, timedelta
from jose import jwt
import bcrypt
import secrets
import logging

# Handle both relative and absolute imports
try:
    from api.dependencies import get_db_session
    from models.user import User
    from core.config import settings
except ImportError:
    from api.dependencies import get_db_session
    from models.user import User
    try:
        from core.config import settings
    except ImportError:
        # Fallback settings for development
        class Settings:
            SECRET_KEY = "dev-secret-key-change-in-production"
            ALGORITHM = "HS256"
            ACCESS_TOKEN_EXPIRE_MINUTES = 30
            REFRESH_TOKEN_EXPIRE_DAYS = 7
        settings = Settings()


logger = logging.getLogger(__name__)
router = APIRouter(prefix="/auth", tags=["authentication"])
security = HTTPBearer()


# Request/Response Models
class RegisterRequest(BaseModel):
    """User registration request"""
    email: EmailStr
    password: str = Field(..., min_length=8, description="Password (min 8 characters)")
    first_name: str
    last_name: str
    role: str = Field(default="student", pattern="^(student|coach|admin)$")


class LoginRequest(BaseModel):
    """User login request"""
    email: EmailStr
    password: str


class TokenResponse(BaseModel):
    """Token response"""
    access_token: str
    refresh_token: str
    token_type: str = "bearer"
    expires_in: int
    state_version: Optional[str] = None
    state_cleared: bool = False


class RefreshRequest(BaseModel):
    """Refresh token request"""
    refresh_token: str


class MFASetupResponse(BaseModel):
    """MFA setup response"""
    secret: str
    qr_code_url: str
    backup_codes: list[str]


class MFAVerifyRequest(BaseModel):
    """MFA verification request"""
    code: str


class PasswordResetRequest(BaseModel):
    """Password reset request"""
    email: EmailStr


class PasswordResetConfirm(BaseModel):
    """Password reset confirmation"""
    token: str
    new_password: str = Field(..., min_length=8)


# Helper Functions
def hash_password(password: str) -> str:
    """Hash a password using bcrypt"""
    salt = bcrypt.gensalt()
    return bcrypt.hashpw(password.encode('utf-8'), salt).decode('utf-8')


def verify_password(plain_password: str, hashed_password: str) -> bool:
    """Verify a password against its hash"""
    return bcrypt.checkpw(
        plain_password.encode('utf-8'),
        hashed_password.encode('utf-8')
    )


def create_access_token(data: Dict[str, Any]) -> str:
    """Create JWT access token"""
    to_encode = data.copy()
    expire = datetime.utcnow() + timedelta(minutes=settings.ACCESS_TOKEN_EXPIRE_MINUTES)
    to_encode.update({"exp": expire, "type": "access"})

    return jwt.encode(to_encode, settings.SECRET_KEY, algorithm=settings.ALGORITHM)


def create_refresh_token(data: Dict[str, Any]) -> str:
    """Create JWT refresh token"""
    to_encode = data.copy()
    expire = datetime.utcnow() + timedelta(days=settings.REFRESH_TOKEN_EXPIRE_DAYS)
    to_encode.update({"exp": expire, "type": "refresh"})

    return jwt.encode(to_encode, settings.SECRET_KEY, algorithm=settings.ALGORITHM)


def decode_token(token: str) -> Dict[str, Any]:
    """Decode and verify JWT token"""
    try:
        payload = jwt.decode(token, settings.SECRET_KEY, algorithms=[settings.ALGORITHM])
        return payload
    except jwt.ExpiredSignatureError:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Token has expired"
        )
    except jwt.JWTError:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid token"
        )


async def get_current_user(
    credentials: HTTPAuthorizationCredentials = Depends(security),
    db_session = Depends(get_db_session)
) -> User:
    """Get current authenticated user from token"""
    token = credentials.credentials
    payload = decode_token(token)

    if payload.get("type") != "access":
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid token type"
        )

    user_id = payload.get("sub")
    if not user_id:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid token payload"
        )

    # Get user from database
    if db_session:
        user = db_session.query(User).filter(User.id == user_id).first()
        if not user:
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="User not found"
            )
        return user
    else:
        # Fallback for development without database
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Database not configured"
        )


# Routes
@router.post("/register", response_model=TokenResponse)
async def register(
    request: RegisterRequest,
    db_session = Depends(get_db_session)
):
    """
    Register a new user

    Creates a new user account and returns access/refresh tokens.
    """
    try:
        logger.info(f"Registration attempt for email: {request.email}")

        if not db_session:
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail="Database not configured"
            )

        # Check if user already exists
        existing_user = db_session.query(User).filter(User.email == request.email).first()
        if existing_user:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="User with this email already exists"
            )

        # Create new user
        hashed_pw = hash_password(request.password)
        new_user = User(
            email=request.email,
            password_hash=hashed_pw,
            first_name=request.first_name,
            last_name=request.last_name,
            role=request.role,
            is_active=True,
            mfa_enabled=False
        )

        db_session.add(new_user)
        db_session.commit()
        db_session.refresh(new_user)

        # Generate tokens
        token_data = {"sub": str(new_user.id), "email": new_user.email, "role": new_user.role}
        access_token = create_access_token(token_data)
        refresh_token = create_refresh_token(token_data)

        logger.info(f"User registered successfully: {request.email}")

        return TokenResponse(
            access_token=access_token,
            refresh_token=refresh_token,
            expires_in=settings.ACCESS_TOKEN_EXPIRE_MINUTES * 60
        )

    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Registration error: {e}", exc_info=True)
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Registration failed"
        )


@router.post("/login", response_model=TokenResponse)
async def login(
    request: LoginRequest,
    db_session = Depends(get_db_session)
):
    """
    Login with email and password

    Returns access and refresh tokens on successful authentication.
    """
    try:
        logger.info(f"Login attempt for email: {request.email}")

        if not db_session:
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail="Database not configured"
            )

        # Get user
        user = db_session.query(User).filter(User.email == request.email).first()
        if not user:
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Invalid email or password"
            )

        # Verify password
        if not verify_password(request.password, user.password_hash):
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Invalid email or password"
            )

        # Check if user is active
        if not user.is_active:
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Account is disabled"
            )

        # HARD REQUIREMENT: Reset new-huda account data on every login
        # This ensures clean slate for testing assessment progression
        new_state_version = None
        state_cleared = False

        if request.email == "new-huda@ivylevel.com" or user.email == "new-huda@ivylevel.com":
            logger.info(f"[AUTO-RESET] Using state_transaction for new-huda reset")
            try:
                # Import here to avoid circular dependency
                import psycopg2
                import os
                from state.manager import state_transaction, StateTransactionError

                DATABASE_URL = os.getenv("DATABASE_URL", "postgresql://postgres:postgres@localhost:5432/ivylevel")
                db_conn = psycopg2.connect(DATABASE_URL)
                cur = db_conn.cursor()

                # Get student_id for new-huda
                student_id = "new-huda"

                # Use state_transaction for guaranteed commit
                with state_transaction(db_conn, "login_reset", student_id) as txn:
                    # Delete ONLY assessment-related data (tables with student_id column)
                    tables_to_clear = [
                        "conversation_history",  # ✅ FIX: Clear conversation messages
                        "question_history",
                        "assessment_debug_traces",
                        "vital_facts",
                        "student_facts",
                        "assessment_sessions",
                        "fact_observations",
                        "eq_enhancement_telemetry",
                        "eq_calibration_stats",
                    ]

                    deleted_counts = {}
                    for table in tables_to_clear:
                        try:
                            cur.execute(f"DELETE FROM {table} WHERE student_id = %s", (student_id,))
                            deleted_counts[table] = cur.rowcount
                        except Exception as e:
                            # Table might not exist or have different schema
                            logger.warning(f"[AUTO-RESET] Could not clear {table}: {e}")
                            deleted_counts[table] = 0
                            # DO NOT abort transaction - continue clearing other tables
                            db_conn.rollback()  # Rollback failed statement
                            # Get a fresh cursor after rollback
                            cur.close()
                            cur = db_conn.cursor()

                    # conversation_state is handled by state_transaction
                    # Clear its data but version will be updated by txn.commit()
                    try:
                        cur.execute("""
                            UPDATE conversation_state
                            SET current_phase = 1,
                                current_layer = 1,
                                facts_collected = 0,
                                message_count = 0,
                                questions_asked = '[]'::jsonb,
                                conversation_history = '[]'::jsonb,
                                welcome_sent = FALSE
                            WHERE student_id = %s
                        """, (student_id,))
                        deleted_counts['conversation_state'] = cur.rowcount
                    except Exception as e:
                        logger.warning(f"[AUTO-RESET] Could not clear conversation_state: {e}")

                    # Commit with verification (5s timeout)
                    new_version = txn.commit(student_id, timeout=5.0)
                    new_state_version = str(new_version.id)
                    state_cleared = True

                    total_deleted = sum(deleted_counts.values())
                    logger.info(f"[AUTO-RESET] Deleted {total_deleted} total records from {len(tables_to_clear)} tables")
                    logger.info(f"[AUTO-RESET] Details: {deleted_counts}")
                    logger.info(f"[AUTO-RESET] State version: {new_state_version}")
                    logger.info(f"[AUTO-RESET] new-huda account reset complete - clean slate ready")

                cur.close()
                db_conn.close()

            except StateTransactionError as e:
                logger.error(f"[AUTO-RESET] State transaction failed: {e}", exc_info=True)
                # Continue with login even if reset fails
            except Exception as reset_error:
                logger.error(f"[AUTO-RESET] Failed to reset new-huda data: {reset_error}", exc_info=True)
                # Continue with login even if reset fails

        # Check MFA
        if user.mfa_enabled:
            # Return temporary token for MFA verification
            temp_token = create_access_token({
                "sub": str(user.id),
                "email": user.email,
                "mfa_required": True
            })
            return {
                "access_token": temp_token,
                "refresh_token": "",
                "mfa_required": True,
                "expires_in": 300  # 5 minutes to complete MFA
            }

        # Generate tokens
        token_data = {"sub": str(user.id), "email": user.email, "role": user.role}
        access_token = create_access_token(token_data)
        refresh_token = create_refresh_token(token_data)

        # Update last login
        user.last_login_at = datetime.utcnow()
        db_session.commit()

        logger.info(f"User logged in successfully: {request.email}")

        return TokenResponse(
            access_token=access_token,
            refresh_token=refresh_token,
            expires_in=settings.ACCESS_TOKEN_EXPIRE_MINUTES * 60,
            state_version=new_state_version,
            state_cleared=state_cleared
        )

    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Login error: {e}", exc_info=True)
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Login failed"
        )


@router.post("/refresh", response_model=TokenResponse)
async def refresh_token(request: RefreshRequest):
    """
    Refresh access token using refresh token

    Returns a new access token.
    """
    try:
        # Decode refresh token
        payload = decode_token(request.refresh_token)

        if payload.get("type") != "refresh":
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Invalid token type"
            )

        # Generate new access token
        token_data = {
            "sub": payload.get("sub"),
            "email": payload.get("email"),
            "role": payload.get("role")
        }
        access_token = create_access_token(token_data)

        return TokenResponse(
            access_token=access_token,
            refresh_token=request.refresh_token,
            expires_in=settings.ACCESS_TOKEN_EXPIRE_MINUTES * 60
        )

    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Token refresh error: {e}", exc_info=True)
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Token refresh failed"
        )


@router.get("/me")
async def get_current_user_info(
    current_user: User = Depends(get_current_user),
    db_session = Depends(get_db_session)
):
    """
    Get current user information

    Returns the authenticated user's profile, including student_id if they're a student.
    """
    # Look up student_id from students table based on email
    student_id = None
    if current_user.role == "student":
        from sqlalchemy import text
        result = db_session.execute(
            text("SELECT student_id FROM students WHERE email = :email"),
            {"email": current_user.email}
        ).first()
        if result:
            student_id = result[0]

    return {
        "id": current_user.id,  # Return as integer (matches database)
        "email": current_user.email,
        "first_name": current_user.first_name,
        "last_name": current_user.last_name,
        "role": current_user.role,
        "student_id": student_id,  # NEW: Include student_id for students
        "mfa_enabled": current_user.mfa_enabled,
        "is_active": current_user.is_active,
        "is_verified": current_user.is_verified,
        "created_at": current_user.created_at.isoformat() if current_user.created_at else None,
        "last_login_at": current_user.last_login_at.isoformat() if current_user.last_login_at else None
    }


@router.post("/logout")
async def logout(current_user: User = Depends(get_current_user)):
    """
    Logout current user

    In a production system, this would invalidate the token.
    For JWT, we rely on token expiration.
    """
    logger.info(f"User logged out: {current_user.email}")

    return {
        "success": True,
        "message": "Logged out successfully"
    }


@router.post("/mfa/setup", response_model=MFASetupResponse)
async def setup_mfa(current_user: User = Depends(get_current_user)):
    """
    Setup MFA for current user

    Returns TOTP secret and QR code URL for authenticator apps.
    """
    # Generate TOTP secret
    secret = secrets.token_hex(20)

    # Generate backup codes
    backup_codes = [secrets.token_hex(4) for _ in range(10)]

    # QR code URL (for authenticator apps)
    qr_code_url = f"otpauth://totp/IvyLevel:{current_user.email}?secret={secret}&issuer=IvyLevel"

    return MFASetupResponse(
        secret=secret,
        qr_code_url=qr_code_url,
        backup_codes=backup_codes
    )


@router.post("/mfa/enable")
async def enable_mfa(
    request: MFAVerifyRequest,
    current_user: User = Depends(get_current_user),
    db_session = Depends(get_db_session)
):
    """
    Enable MFA after verifying code

    Requires user to verify TOTP code from authenticator app.
    """
    # In production, verify TOTP code here
    # For now, accept any 6-digit code

    if len(request.code) != 6 or not request.code.isdigit():
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Invalid MFA code"
        )

    # Enable MFA
    current_user.mfa_enabled = True
    db_session.commit()

    return {
        "success": True,
        "message": "MFA enabled successfully"
    }


@router.post("/password/reset")
async def request_password_reset(request: PasswordResetRequest):
    """
    Request password reset

    Sends password reset email to user.
    """
    # In production, send email with reset token
    # For now, just log the request

    logger.info(f"Password reset requested for: {request.email}")

    return {
        "success": True,
        "message": "If an account exists with this email, a password reset link has been sent."
    }


@router.post("/password/reset/confirm")
async def confirm_password_reset(
    request: PasswordResetConfirm,
    db_session = Depends(get_db_session)
):
    """
    Confirm password reset with token

    Updates user password after verifying reset token.
    """
    # Decode reset token
    payload = decode_token(request.token)

    if payload.get("type") != "reset":
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Invalid reset token"
        )

    user_id = payload.get("sub")

    # Get user
    user = db_session.query(User).filter(User.id == user_id).first()
    if not user:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="User not found"
        )

    # Update password
    user.password_hash = hash_password(request.new_password)
    db_session.commit()

    logger.info(f"Password reset completed for user: {user.email}")

    return {
        "success": True,
        "message": "Password reset successfully"
    }
