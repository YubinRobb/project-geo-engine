"""
Project database model
"""

from sqlalchemy import Column, String, Integer, Text, CheckConstraint, UniqueConstraint
from sqlalchemy.dialects.postgresql import UUID, JSONB
from sqlalchemy.orm import relationship
import uuid

from .base import Base, TimestampMixin, UUIDMixin


class Project(Base, UUIDMixin, TimestampMixin):
    """Project model for content strategy projects"""
    
    __tablename__ = "projects"
    
    # Foreign Keys
    user_id = Column(
        UUID(as_uuid=True),
        nullable=False,
        index=True
    )
    
    # Core Fields
    name = Column(
        String(100),
        nullable=False
    )
    
    content_pillars = Column(
        JSONB,
        nullable=False
    )
    
    total_articles_goal = Column(
        Integer,
        nullable=False
    )
    
    # Optional Fields
    target_audience = Column(Text, nullable=True)
    industry = Column(Text, nullable=True)
    brand_voice = Column(Text, nullable=True)
    
    # Relationships
    articles = relationship(
        "Article",
        back_populates="project",
        cascade="all, delete-orphan",
        lazy="dynamic"
    )
    
    ai_jobs = relationship(
        "AIJob",
        back_populates="project",
        cascade="all, delete-orphan",
        lazy="dynamic"
    )
    
    # Constraints
    __table_args__ = (
        CheckConstraint(
            "length(name) > 0 AND length(name) <= 100",
            name="projects_name_length_check"
        ),
        CheckConstraint(
            "total_articles_goal > 0 AND total_articles_goal <= 1000",
            name="projects_articles_goal_check"
        ),
        CheckConstraint(
            "jsonb_array_length(content_pillars) >= 1",
            name="projects_content_pillars_check"
        ),
        UniqueConstraint(
            "user_id", "name",
            name="projects_name_user_unique"
        ),
    )
    
    def __repr__(self):
        return f"<Project(id={self.id}, name='{self.name}', user_id={self.user_id})>"
    
    @property
    def articles_count(self) -> int:
        """Get total number of articles in this project"""
        return self.articles.count()
    
    @property
    def approved_count(self) -> int:
        """Get number of approved articles"""
        from .article import ArticleStatus
        return self.articles.filter_by(status=ArticleStatus.APPROVED).count()
    
    @property
    def pending_review_count(self) -> int:
        """Get number of articles pending review"""
        from .article import ArticleStatus
        return self.articles.filter_by(status=ArticleStatus.PENDING_REVIEW).count()
    
    @property
    def generating_count(self) -> int:
        """Get number of articles currently being generated"""
        from .article import ArticleStatus
        return self.articles.filter_by(status=ArticleStatus.GENERATING).count()
    
    @property
    def progress_percentage(self) -> float:
        """Calculate progress percentage based on approved articles"""
        if self.total_articles_goal == 0:
            return 0.0
        return min(100.0, (self.approved_count / self.total_articles_goal) * 100.0)
