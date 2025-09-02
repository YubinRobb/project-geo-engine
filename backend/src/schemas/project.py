"""
Project Pydantic schemas
"""

from pydantic import BaseModel, Field, validator
from typing import List, Optional
from uuid import UUID

from .common import BaseSchema, TimestampMixin, UUIDMixin


class ProjectCreate(BaseModel):
    """Schema for creating a new project"""
    
    name: str = Field(
        ...,
        min_length=1,
        max_length=100,
        description="Project name"
    )
    
    content_pillars: List[str] = Field(
        ...,
        min_items=1,
        max_items=10,
        description="List of content pillars for the project"
    )
    
    total_articles_goal: int = Field(
        ...,
        ge=1,
        le=1000,
        description="Target number of articles to generate"
    )
    
    target_audience: Optional[str] = Field(
        None,
        max_length=500,
        description="Description of target audience"
    )
    
    industry: Optional[str] = Field(
        None,
        max_length=100,
        description="Industry or sector"
    )
    
    brand_voice: Optional[str] = Field(
        None,
        max_length=500,
        description="Brand voice and tone guidelines"
    )
    
    @validator('content_pillars')
    def validate_content_pillars(cls, v):
        """Validate content pillars"""
        if not v:
            raise ValueError("At least one content pillar is required")
        
        # Remove empty strings and duplicates
        pillars = list(set(pillar.strip() for pillar in v if pillar.strip()))
        
        if not pillars:
            raise ValueError("Content pillars cannot be empty")
        
        if len(pillars) > 10:
            raise ValueError("Maximum 10 content pillars allowed")
        
        return pillars


class ProjectUpdate(BaseModel):
    """Schema for updating a project"""
    
    name: Optional[str] = Field(
        None,
        min_length=1,
        max_length=100,
        description="Project name"
    )
    
    content_pillars: Optional[List[str]] = Field(
        None,
        min_items=1,
        max_items=10,
        description="List of content pillars for the project"
    )
    
    total_articles_goal: Optional[int] = Field(
        None,
        ge=1,
        le=1000,
        description="Target number of articles to generate"
    )
    
    target_audience: Optional[str] = Field(
        None,
        max_length=500,
        description="Description of target audience"
    )
    
    industry: Optional[str] = Field(
        None,
        max_length=100,
        description="Industry or sector"
    )
    
    brand_voice: Optional[str] = Field(
        None,
        max_length=500,
        description="Brand voice and tone guidelines"
    )
    
    @validator('content_pillars')
    def validate_content_pillars(cls, v):
        """Validate content pillars"""
        if v is not None:
            # Remove empty strings and duplicates
            pillars = list(set(pillar.strip() for pillar in v if pillar.strip()))
            
            if not pillars:
                raise ValueError("Content pillars cannot be empty")
            
            if len(pillars) > 10:
                raise ValueError("Maximum 10 content pillars allowed")
            
            return pillars
        return v


class ProjectResponse(BaseSchema, UUIDMixin, TimestampMixin):
    """Schema for project response"""
    
    user_id: UUID = Field(..., description="User ID who owns the project")
    name: str = Field(..., description="Project name")
    content_pillars: List[str] = Field(..., description="Content pillars")
    total_articles_goal: int = Field(..., description="Target number of articles")
    target_audience: Optional[str] = Field(None, description="Target audience")
    industry: Optional[str] = Field(None, description="Industry")
    brand_voice: Optional[str] = Field(None, description="Brand voice")


class ProjectWithStats(ProjectResponse):
    """Schema for project response with statistics"""
    
    total_articles: int = Field(..., description="Total number of articles")
    approved_articles: int = Field(..., description="Number of approved articles")
    pending_review: int = Field(..., description="Number of articles pending review")
    generating: int = Field(..., description="Number of articles being generated")
    progress_percentage: float = Field(..., description="Progress percentage")


class GenerateMatrixRequest(BaseModel):
    """Schema for generating article matrix"""
    
    additional_context: Optional[str] = Field(
        None,
        max_length=1000,
        description="Additional context for article generation"
    )
    
    focus_keywords: Optional[List[str]] = Field(
        None,
        max_items=20,
        description="Keywords to focus on for article ideas"
    )
    
    content_types: Optional[List[str]] = Field(
        None,
        max_items=10,
        description="Preferred content types (e.g., 'how-to', 'listicle', 'guide')"
    )
