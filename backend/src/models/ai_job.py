"""
AI Job database model for tracking async operations
"""

from sqlalchemy import Column, String, Text, Integer, DateTime, ForeignKey, CheckConstraint
from sqlalchemy.dialects.postgresql import UUID, JSONB
from sqlalchemy.orm import relationship
from enum import Enum
import uuid

from .base import Base, TimestampMixin, UUIDMixin


class JobStatus(str, Enum):
    """Job status enumeration"""
    QUEUED = "QUEUED"
    PROCESSING = "PROCESSING"
    COMPLETED = "COMPLETED"
    FAILED = "FAILED"
    CANCELLED = "CANCELLED"


class JobType(str, Enum):
    """Job type enumeration"""
    GENERATE_DRAFT = "GENERATE_DRAFT"
    REVISE_ARTICLE = "REVISE_ARTICLE"
    GENERATE_MATRIX = "GENERATE_MATRIX"


class AIJob(Base, UUIDMixin, TimestampMixin):
    """AI Job model for tracking async AI operations"""
    
    __tablename__ = "ai_jobs"
    
    # Foreign Keys
    user_id = Column(
        UUID(as_uuid=True),
        nullable=False,
        index=True
    )
    
    project_id = Column(
        UUID(as_uuid=True),
        ForeignKey("projects.id", ondelete="CASCADE"),
        nullable=True,
        index=True
    )
    
    article_id = Column(
        UUID(as_uuid=True),
        ForeignKey("articles.id", ondelete="CASCADE"),
        nullable=True,
        index=True
    )
    
    # Core Fields
    job_type = Column(
        String,
        nullable=False
    )
    
    status = Column(
        String,
        nullable=False,
        default=JobStatus.QUEUED.value,
        index=True
    )
    
    # SQS Integration
    sqs_message_id = Column(String, nullable=True)
    
    # Job Data
    input_data = Column(JSONB, nullable=True)
    output_data = Column(JSONB, nullable=True)
    error_message = Column(Text, nullable=True)
    
    # Retry Logic
    attempts = Column(Integer, nullable=False, default=0)
    max_attempts = Column(Integer, nullable=False, default=3)
    
    # Timing
    started_at = Column(DateTime(timezone=True), nullable=True)
    completed_at = Column(DateTime(timezone=True), nullable=True)
    
    # Relationships
    project = relationship("Project", back_populates="ai_jobs")
    article = relationship("Article", back_populates="ai_jobs")
    
    # Constraints
    __table_args__ = (
        CheckConstraint(
            f"job_type IN ('{JobType.GENERATE_DRAFT.value}', '{JobType.REVISE_ARTICLE.value}', "
            f"'{JobType.GENERATE_MATRIX.value}')",
            name="ai_jobs_type_check"
        ),
        CheckConstraint(
            f"status IN ('{JobStatus.QUEUED.value}', '{JobStatus.PROCESSING.value}', "
            f"'{JobStatus.COMPLETED.value}', '{JobStatus.FAILED.value}', '{JobStatus.CANCELLED.value}')",
            name="ai_jobs_status_check"
        ),
        CheckConstraint(
            "attempts >= 0",
            name="ai_jobs_attempts_check"
        ),
        CheckConstraint(
            "max_attempts > 0",
            name="ai_jobs_max_attempts_check"
        ),
        # Ensure article belongs to the same project if both are specified
        CheckConstraint(
            """
            (article_id IS NULL) OR 
            (project_id IS NOT NULL AND EXISTS (
                SELECT 1 FROM articles 
                WHERE id = article_id AND project_id = ai_jobs.project_id
            ))
            """,
            name="ai_jobs_article_project_match"
        ),
    )
    
    def __repr__(self):
        return f"<AIJob(id={self.id}, type='{self.job_type}', status='{self.status}')>"
    
    @property
    def is_completed(self) -> bool:
        """Check if job is in a completed state"""
        return self.status in [
            JobStatus.COMPLETED.value,
            JobStatus.FAILED.value,
            JobStatus.CANCELLED.value
        ]
    
    @property
    def is_active(self) -> bool:
        """Check if job is currently active"""
        return self.status in [JobStatus.QUEUED.value, JobStatus.PROCESSING.value]
    
    @property
    def can_retry(self) -> bool:
        """Check if job can be retried"""
        return (
            self.status == JobStatus.FAILED.value and
            self.attempts < self.max_attempts
        )
    
    @property
    def duration_seconds(self) -> float:
        """Calculate job duration in seconds"""
        if not self.started_at:
            return 0.0
        
        end_time = self.completed_at or self.updated_at
        return (end_time - self.started_at).total_seconds()
