"""
Supabase authentication utilities
"""

from typing import Optional, Dict, Any
from uuid import UUID
import jwt
import structlog
from supabase import create_client, Client
from pydantic import BaseModel

from ..core.config import settings
from ..core.exceptions import AuthenticationError, AuthorizationError

logger = structlog.get_logger(__name__)


class AuthUser(BaseModel):
    """Authenticated user model"""
    id: UUID
    email: str
    email_verified: bool = False
    phone: Optional[str] = None
    user_metadata: Dict[str, Any] = {}
    app_metadata: Dict[str, Any] = {}
    
    class Config:
        from_attributes = True


def create_supabase_client() -> Optional[Client]:
    """Create Supabase client for authentication"""
    try:
        if not settings.supabase_url or not settings.supabase_anon_key:
            logger.warning("Supabase configuration missing")
            return None
            
        return create_client(
            settings.supabase_url,
            settings.supabase_anon_key
        )
    except Exception as e:
        logger.error("Failed to create Supabase client", error=str(e))
        return None


def verify_token(token: str) -> Optional[Dict[str, Any]]:
    """
    Verify JWT token from Supabase
    Returns the decoded payload if valid, None otherwise
    """
    try:
        if not token:
            return None
            
        # Remove 'Bearer ' prefix if present
        if token.startswith('Bearer '):
            token = token[7:]
        
        # For development, we can skip JWT verification if no secret is configured
        if settings.debug and not settings.secret_key:
            logger.warning("JWT verification skipped in debug mode")
            # Return a mock payload for development
            return {
                "sub": "00000000-0000-0000-0000-000000000000",
                "email": "dev@example.com",
                "email_verified": True,
                "aud": "authenticated",
                "role": "authenticated"
            }
        
        # Verify JWT token
        if not settings.secret_key:
            raise AuthenticationError("JWT secret not configured")
            
        payload = jwt.decode(
            token,
            settings.secret_key,
            algorithms=[settings.algorithm],
            audience="authenticated"
        )
        
        return payload
        
    except jwt.ExpiredSignatureError:
        logger.warning("JWT token expired")
        return None
    except jwt.InvalidTokenError as e:
        logger.warning("Invalid JWT token", error=str(e))
        return None
    except Exception as e:
        logger.error("JWT verification failed", error=str(e))
        return None


def get_user_from_payload(payload: Dict[str, Any]) -> Optional[AuthUser]:
    """Convert JWT payload to AuthUser object"""
    try:
        user_id = payload.get("sub")
        if not user_id:
            return None
            
        return AuthUser(
            id=UUID(user_id),
            email=payload.get("email", ""),
            email_verified=payload.get("email_verified", False),
            phone=payload.get("phone"),
            user_metadata=payload.get("user_metadata", {}),
            app_metadata=payload.get("app_metadata", {})
        )
        
    except (ValueError, TypeError) as e:
        logger.warning("Failed to parse user from payload", error=str(e))
        return None


def get_current_user(token: str) -> Optional[AuthUser]:
    """
    Get current authenticated user from JWT token
    """
    payload = verify_token(token)
    if not payload:
        return None
        
    return get_user_from_payload(payload)


def get_current_user_id(token: str) -> Optional[UUID]:
    """
    Get current user ID from JWT token
    """
    user = get_current_user(token)
    return user.id if user else None


async def refresh_user_session(refresh_token: str) -> Optional[Dict[str, Any]]:
    """
    Refresh user session using refresh token
    """
    try:
        supabase = create_supabase_client()
        if not supabase:
            return None
            
        response = supabase.auth.refresh_session(refresh_token)
        
        if response.session:
            return {
                "access_token": response.session.access_token,
                "refresh_token": response.session.refresh_token,
                "expires_at": response.session.expires_at,
                "user": response.user
            }
            
        return None
        
    except Exception as e:
        logger.error("Failed to refresh session", error=str(e))
        return None


async def sign_out_user(access_token: str) -> bool:
    """
    Sign out user by invalidating the session
    """
    try:
        supabase = create_supabase_client()
        if not supabase:
            return False
            
        # Set the session for the client
        supabase.auth.set_session(access_token, "")
        
        # Sign out
        supabase.auth.sign_out()
        
        return True
        
    except Exception as e:
        logger.error("Failed to sign out user", error=str(e))
        return False


def validate_user_permissions(user: AuthUser, required_role: Optional[str] = None) -> bool:
    """
    Validate user permissions
    """
    try:
        # Check if user is authenticated
        if not user or not user.id:
            return False
            
        # Check email verification if required
        if settings.require_email_verification and not user.email_verified:
            return False
            
        # Check role if specified
        if required_role:
            user_role = user.app_metadata.get("role", "user")
            if user_role != required_role and user_role != "admin":
                return False
                
        return True
        
    except Exception as e:
        logger.error("Permission validation failed", error=str(e))
        return False
