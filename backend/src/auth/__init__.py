"""
Authentication module for GEO-Engine backend
"""

from .supabase_auth import (
    get_current_user,
    get_current_user_id,
    verify_token,
    create_supabase_client,
    AuthUser
)
from .dependencies import (
    require_auth,
    optional_auth,
    get_user_from_token
)

__all__ = [
    "get_current_user",
    "get_current_user_id", 
    "verify_token",
    "create_supabase_client",
    "AuthUser",
    "require_auth",
    "optional_auth",
    "get_user_from_token"
]
