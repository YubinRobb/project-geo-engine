"""
Article Pydantic schemas
"""

from pydantic import BaseModel, Field, validator
from typing import List, Optional
from uuid import UUID
from enum import Enum

from .common import BaseSchema, TimestampMixin, UUIDMixin
from ..models.article import ArticleStatus, DifficultyLevel


class ArticleCreate(BaseModel):
    """Schema for creating a new article"""

    project_id: UUID = Field(
        ...,
        description="Project ID this article belongs to"
    )

    title: str = Field(
        ...,
        min_length=1,
        max_length=200,
        description="Article title"
    )

    pillar: str = Field(
        ...,
        min_length=1,
        description="Content pillar this article belongs to"
    )
    
    meta_description: Optional[str] = Field(
        None,
        max_length=160,
        description="Meta description for SEO"
    )
    
    target_keywords: Optional[List[str]] = Field(
        None,
        max_items=10,
        description="Target keywords for the article"
    )
    
    search_intent: Optional[str] = Field(
        None,
        max_length=500,
        description="Search intent for the article"
    )
    
    difficulty_level: Optional[DifficultyLevel] = Field(
        None,
        description="Difficulty level of the article"
    )
    
    priority_score: Optional[int] = Field(
        None,
        ge=1,
        le=10,
        description="Priority score (1-10)"
    )


class ArticleUpdate(BaseModel):
    """Schema for updating an article"""
    
    title: Optional[str] = Field(
        None,
        min_length=1,
        max_length=200,
        description="Article title"
    )
    
    pillar: Optional[str] = Field(
        None,
        min_length=1,
        description="Content pillar this article belongs to"
    )
    
    draft_content: Optional[str] = Field(
        None,
        description="Article draft content"
    )
    
    meta_description: Optional[str] = Field(
        None,
        max_length=160,
        description="Meta description for SEO"
    )
    
    target_keywords: Optional[List[str]] = Field(
        None,
        max_items=10,
        description="Target keywords for the article"
    )
    
    search_intent: Optional[str] = Field(
        None,
        max_length=500,
        description="Search intent for the article"
    )
    
    difficulty_level: Optional[DifficultyLevel] = Field(
        None,
        description="Difficulty level of the article"
    )
    
    priority_score: Optional[int] = Field(
        None,
        ge=1,
        le=10,
        description="Priority score (1-10)"
    )


class ArticleStatusUpdate(BaseModel):
    """Schema for updating article status"""
    
    status: ArticleStatus = Field(
        ...,
        description="New article status"
    )
    
    feedback: Optional[str] = Field(
        None,
        max_length=1000,
        description="Feedback for status change (especially for rejections)"
    )


class ArticleResponse(BaseSchema, UUIDMixin, TimestampMixin):
    """Schema for article response"""
    
    project_id: UUID = Field(..., description="Project ID")
    user_id: UUID = Field(..., description="User ID")
    title: str = Field(..., description="Article title")
    pillar: str = Field(..., description="Content pillar")
    status: ArticleStatus = Field(..., description="Article status")
    draft_content: Optional[str] = Field(None, description="Draft content")
    meta_description: Optional[str] = Field(None, description="Meta description")
    target_keywords: Optional[List[str]] = Field(None, description="Target keywords")
    search_intent: Optional[str] = Field(None, description="Search intent")
    difficulty_level: Optional[DifficultyLevel] = Field(None, description="Difficulty level")
    priority_score: Optional[int] = Field(None, description="Priority score")
    word_count: Optional[int] = Field(None, description="Word count")
    ai_generation_attempts: int = Field(..., description="Number of AI generation attempts")
    last_generated_at: Optional[str] = Field(None, description="Last generation timestamp")


class GenerateDraftsRequest(BaseModel):
    """Schema for generating drafts for multiple articles"""
    
    article_ids: List[UUID] = Field(
        ...,
        min_items=1,
        max_items=50,
        description="List of article IDs to generate drafts for"
    )
    
    additional_instructions: Optional[str] = Field(
        None,
        max_length=1000,
        description="Additional instructions for content generation"
    )
    
    tone: Optional[str] = Field(
        None,
        max_length=100,
        description="Tone for the articles (e.g., 'professional', 'casual', 'technical')"
    )
    
    word_count_target: Optional[int] = Field(
        None,
        ge=100,
        le=5000,
        description="Target word count for articles"
    )


class RevisionRequest(BaseModel):
    """Schema for requesting article revision"""
    
    feedback: str = Field(
        ...,
        min_length=10,
        max_length=1000,
        description="Feedback for revision"
    )
    
    revision_type: Optional[str] = Field(
        None,
        description="Type of revision needed (e.g., 'tone', 'length', 'accuracy')"
    )
    
    priority: Optional[str] = Field(
        None,
        description="Priority level for the revision"
    )


class ExportArticlesRequest(BaseModel):
    """Schema for exporting articles"""
    
    article_ids: Optional[List[UUID]] = Field(
        None,
        description="Specific article IDs to export (if None, exports all approved)"
    )
    
    format: str = Field(
        "markdown",
        description="Export format (markdown, html, docx)"
    )
    
    include_metadata: bool = Field(
        True,
        description="Whether to include article metadata in export"
    )
    
    @validator('format')
    def validate_format(cls, v):
        """Validate export format"""
        allowed_formats = ['markdown', 'html', 'docx', 'csv']
        if v not in allowed_formats:
            raise ValueError(f"Format must be one of: {', '.join(allowed_formats)}")
        return v
