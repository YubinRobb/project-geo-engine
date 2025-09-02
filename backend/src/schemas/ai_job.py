"""
AI Job Pydantic schemas
"""

from pydantic import BaseModel, Field
from typing import Optional, Any, Dict
from uuid import UUID
from datetime import datetime

from .common import BaseSchema, TimestampMixin, UUIDMixin
from ..models.ai_job import JobStatus, JobType


class AIJobCreate(BaseModel):
    """Schema for creating a new AI job"""
    
    job_type: JobType = Field(
        ...,
        description="Type of AI job to create"
    )
    
    project_id: Optional[UUID] = Field(
        None,
        description="Project ID (required for some job types)"
    )
    
    article_id: Optional[UUID] = Field(
        None,
        description="Article ID (required for article-specific jobs)"
    )
    
    input_data: Optional[Dict[str, Any]] = Field(
        None,
        description="Input data for the job"
    )
    
    max_attempts: Optional[int] = Field(
        3,
        ge=1,
        le=10,
        description="Maximum number of retry attempts"
    )


class AIJobResponse(BaseSchema, UUIDMixin, TimestampMixin):
    """Schema for AI job response"""
    
    user_id: UUID = Field(..., description="User ID")
    project_id: Optional[UUID] = Field(None, description="Project ID")
    article_id: Optional[UUID] = Field(None, description="Article ID")
    job_type: JobType = Field(..., description="Job type")
    status: JobStatus = Field(..., description="Job status")
    sqs_message_id: Optional[str] = Field(None, description="SQS message ID")
    input_data: Optional[Dict[str, Any]] = Field(None, description="Input data")
    output_data: Optional[Dict[str, Any]] = Field(None, description="Output data")
    error_message: Optional[str] = Field(None, description="Error message if failed")
    attempts: int = Field(..., description="Number of attempts made")
    max_attempts: int = Field(..., description="Maximum attempts allowed")
    started_at: Optional[datetime] = Field(None, description="Job start time")
    completed_at: Optional[datetime] = Field(None, description="Job completion time")
    
    # Computed properties
    @property
    def is_completed(self) -> bool:
        """Check if job is completed"""
        return self.status in [JobStatus.COMPLETED, JobStatus.FAILED, JobStatus.CANCELLED]
    
    @property
    def is_active(self) -> bool:
        """Check if job is active"""
        return self.status in [JobStatus.QUEUED, JobStatus.PROCESSING]
    
    @property
    def can_retry(self) -> bool:
        """Check if job can be retried"""
        return self.status == JobStatus.FAILED and self.attempts < self.max_attempts
    
    @property
    def duration_seconds(self) -> Optional[float]:
        """Calculate job duration in seconds"""
        if not self.started_at:
            return None
        
        end_time = self.completed_at or self.updated_at
        return (end_time - self.started_at).total_seconds()


class AIJobUpdate(BaseModel):
    """Schema for updating an AI job"""
    
    status: Optional[JobStatus] = Field(
        None,
        description="New job status"
    )
    
    output_data: Optional[Dict[str, Any]] = Field(
        None,
        description="Job output data"
    )
    
    error_message: Optional[str] = Field(
        None,
        description="Error message"
    )
    
    started_at: Optional[datetime] = Field(
        None,
        description="Job start time"
    )
    
    completed_at: Optional[datetime] = Field(
        None,
        description="Job completion time"
    )
