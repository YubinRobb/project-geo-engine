"""
Article database model
"""

from sqlalchemy import Column, String, Text, Integer, DateTime, ForeignKey, CheckConstraint, Index
from sqlalchemy.dialects.postgresql import UUID, ARRAY
from sqlalchemy.orm import relationship
from enum import Enum
import uuid

from .base import Base, TimestampMixin, UUIDMixin


class ArticleStatus(str, Enum):
    """Article status enumeration"""
    NOT_STARTED = "NOT_STARTED"
    GENERATING = "GENERATING"
    PENDING_REVIEW = "PENDING_REVIEW"
    APPROVED = "APPROVED"
    REJECTED = "REJECTED"
    FAILED = "FAILED"


class DifficultyLevel(str, Enum):
    """Article difficulty level enumeration"""
    EASY = "easy"
    MEDIUM = "medium"
    HARD = "hard"


class Article(Base, UUIDMixin, TimestampMixin):
    """Article model for content pieces"""
    
    __tablename__ = "articles"
    
    # Foreign Keys
    project_id = Column(
        UUID(as_uuid=True),
        ForeignKey("projects.id", ondelete="CASCADE"),
        nullable=False,
        index=True
    )
    
    user_id = Column(
        UUID(as_uuid=True),
        nullable=False,
        index=True
    )
    
    # Core Fields
    title = Column(
        String(200),
        nullable=False
    )
    
    pillar = Column(
        String,
        nullable=False,
        index=True
    )
    
    status = Column(
        String,  # Will be constrained to ArticleStatus values
        nullable=False,
        default=ArticleStatus.NOT_STARTED.value,
        index=True
    )
    
    # Content Fields
    draft_content = Column(Text, nullable=True)
    meta_description = Column(Text, nullable=True)
    target_keywords = Column(ARRAY(String), nullable=True)
    search_intent = Column(Text, nullable=True)
    
    # Metadata Fields
    difficulty_level = Column(String, nullable=True)  # easy, medium, hard
    priority_score = Column(Integer, nullable=True)
    word_count = Column(Integer, nullable=True)
    
    # AI Generation Tracking
    ai_generation_attempts = Column(Integer, nullable=False, default=0)
    last_generated_at = Column(DateTime(timezone=True), nullable=True)
    
    # Relationships
    project = relationship("Project", back_populates="articles")
    ai_jobs = relationship(
        "AIJob",
        back_populates="article",
        cascade="all, delete-orphan",
        lazy="dynamic"
    )
    
    # Constraints
    __table_args__ = (
        CheckConstraint(
            "length(title) > 0 AND length(title) <= 200",
            name="articles_title_length_check"
        ),
        CheckConstraint(
            "length(pillar) > 0",
            name="articles_pillar_length_check"
        ),
        CheckConstraint(
            f"status IN ('{ArticleStatus.NOT_STARTED.value}', '{ArticleStatus.GENERATING.value}', "
            f"'{ArticleStatus.PENDING_REVIEW.value}', '{ArticleStatus.APPROVED.value}', "
            f"'{ArticleStatus.REJECTED.value}', '{ArticleStatus.FAILED.value}')",
            name="articles_status_check"
        ),
        CheckConstraint(
            f"difficulty_level IS NULL OR difficulty_level IN ('{DifficultyLevel.EASY.value}', "
            f"'{DifficultyLevel.MEDIUM.value}', '{DifficultyLevel.HARD.value}')",
            name="articles_difficulty_check"
        ),
        CheckConstraint(
            "priority_score IS NULL OR (priority_score >= 1 AND priority_score <= 10)",
            name="articles_priority_score_check"
        ),
        # Composite indexes
        Index("idx_articles_project_status", "project_id", "status"),
        Index("idx_articles_updated_at_desc", "updated_at"),
    )
    
    def __repr__(self):
        return f"<Article(id={self.id}, title='{self.title}', status='{self.status}')>"
    
    @property
    def is_completed(self) -> bool:
        """Check if article is in a completed state"""
        return self.status in [ArticleStatus.APPROVED.value, ArticleStatus.REJECTED.value]
    
    @property
    def is_in_progress(self) -> bool:
        """Check if article is currently being worked on"""
        return self.status in [ArticleStatus.GENERATING.value, ArticleStatus.PENDING_REVIEW.value]
    
    @property
    def can_generate(self) -> bool:
        """Check if article can be sent for AI generation"""
        return self.status in [
            ArticleStatus.NOT_STARTED.value,
            ArticleStatus.REJECTED.value,
            ArticleStatus.FAILED.value
        ]
