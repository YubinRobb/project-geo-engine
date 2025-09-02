"""
Authentication endpoints for the GEO-Engine API
"""

from fastapi import APIRouter, Depends, HTTPException, status
from pydantic import BaseModel, EmailStr
from typing import Optional
import structlog

from ...auth.dependencies import require_auth, optional_auth, AuthUser
from ...auth.supabase_auth import refresh_user_session, sign_out_user
from ...schemas.common import SuccessResponse

logger = structlog.get_logger(__name__)
router = APIRouter()


class LoginRequest(BaseModel):
    """Login request schema"""
    email: EmailStr
    password: str


class RefreshTokenRequest(BaseModel):
    """Refresh token request schema"""
    refresh_token: str


class UserProfileResponse(BaseModel):
    """User profile response schema"""
    id: str
    email: str
    email_verified: bool
    phone: Optional[str] = None
    created_at: Optional[str] = None

    class Config:
        from_attributes = True


@router.post("/login")
async def login(request: LoginRequest):
    """
    User login endpoint
    Note: This is handled by the frontend with Supabase Auth
    The backend only validates tokens
    """
    raise HTTPException(
        status_code=status.HTTP_501_NOT_IMPLEMENTED,
        detail="Login is handled by the frontend with Supabase Auth"
    )


@router.post("/signup")
async def signup(request: LoginRequest):
    """
    User signup endpoint
    Note: This is handled by the frontend with Supabase Auth
    The backend only validates tokens
    """
    raise HTTPException(
        status_code=status.HTTP_501_NOT_IMPLEMENTED,
        detail="Signup is handled by the frontend with Supabase Auth"
    )


@router.post("/logout")
async def logout(current_user: AuthUser = Depends(require_auth)):
    """User logout endpoint"""
    try:
        # Note: In a real implementation, you would get the access token
        # from the request and use it to sign out
        success = await sign_out_user("")

        if success:
            return SuccessResponse(
                message="Successfully logged out",
                timestamp=1234567890  # This should be actual timestamp
            )
        else:
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail="Failed to logout"
            )

    except Exception as e:
        logger.error("Logout failed", error=str(e), user_id=str(current_user.id))
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Logout failed"
        )


@router.post("/refresh")
async def refresh_token(request: RefreshTokenRequest):
    """Refresh token endpoint"""
    try:
        session_data = await refresh_user_session(request.refresh_token)

        if not session_data:
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Invalid or expired refresh token"
            )

        return {
            "access_token": session_data["access_token"],
            "refresh_token": session_data["refresh_token"],
            "expires_at": session_data["expires_at"],
            "token_type": "bearer"
        }

    except HTTPException:
        raise
    except Exception as e:
        logger.error("Token refresh failed", error=str(e))
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Token refresh failed"
        )


@router.get("/me", response_model=UserProfileResponse)
async def get_current_user_profile(current_user: AuthUser = Depends(require_auth)):
    """Get current user profile"""
    return UserProfileResponse(
        id=str(current_user.id),
        email=current_user.email,
        email_verified=current_user.email_verified,
        phone=current_user.phone
    )


@router.get("/verify")
async def verify_token(current_user: Optional[AuthUser] = Depends(optional_auth)):
    """Verify if the current token is valid"""
    if current_user:
        return {
            "valid": True,
            "user_id": str(current_user.id),
            "email": current_user.email
        }
    else:
        return {"valid": False}
