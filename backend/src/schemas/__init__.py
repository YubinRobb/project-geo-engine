"""
Pydantic schemas for request/response validation
"""

from .project import (
    ProjectCreate,
    ProjectUpdate,
    ProjectResponse,
    ProjectWithStats,
    GenerateMatrixRequest
)
from .article import (
    ArticleCreate,
    ArticleUpdate,
    ArticleResponse,
    ArticleStatusUpdate,
    GenerateDraftsRequest,
    RevisionRequest
)
from .ai_job import (
    AIJobResponse,
    AIJobCreate
)
from .common import (
    PaginatedResponse,
    ErrorResponse,
    SuccessResponse
)

__all__ = [
    # Project schemas
    "ProjectCreate",
    "ProjectUpdate", 
    "ProjectResponse",
    "ProjectWithStats",
    "GenerateMatrixRequest",
    
    # Article schemas
    "ArticleCreate",
    "ArticleUpdate",
    "ArticleResponse", 
    "ArticleStatusUpdate",
    "GenerateDraftsRequest",
    "RevisionRequest",
    
    # AI Job schemas
    "AIJobResponse",
    "AIJobCreate",
    
    # Common schemas
    "PaginatedResponse",
    "ErrorResponse",
    "SuccessResponse",
]
