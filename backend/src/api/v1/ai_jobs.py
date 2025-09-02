"""
AI Job endpoints for the GEO-Engine API
"""

from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session
from sqlalchemy import func, and_
from typing import List, Optional
from uuid import UUID
import structlog

from ...database import get_db
from ...models.ai_job import AIJob, JobStatus, JobType
from ...models.article import Article
from ...models.project import Project
from ...schemas.ai_job import AIJobResponse, AIJobCreate, AIJobUpdate
from ...schemas.common import PaginatedResponse, SuccessResponse
from ...auth.dependencies import require_auth, AuthUser
from ...core.exceptions import GeoEngineException

logger = structlog.get_logger(__name__)
router = APIRouter()


@router.get("/", response_model=PaginatedResponse[AIJobResponse])
async def get_ai_jobs(
    page: int = Query(1, ge=1, description="Page number"),
    per_page: int = Query(20, ge=1, le=100, description="Items per page"),
    status: Optional[JobStatus] = Query(None, description="Filter by job status"),
    job_type: Optional[JobType] = Query(None, description="Filter by job type"),
    project_id: Optional[UUID] = Query(None, description="Filter by project ID"),
    current_user: AuthUser = Depends(require_auth),
    db: Session = Depends(get_db)
):
    """Get all AI jobs for the authenticated user with optional filtering"""
    try:
        # Build query with filters
        query = db.query(AIJob).filter(AIJob.user_id == current_user.id)
        
        if status:
            query = query.filter(AIJob.status == status.value)
        
        if job_type:
            query = query.filter(AIJob.job_type == job_type.value)
            
        if project_id:
            # Verify project belongs to user
            project = db.query(Project).filter(
                Project.id == project_id,
                Project.user_id == current_user.id
            ).first()
            
            if not project:
                raise HTTPException(status_code=404, detail="Project not found")
                
            query = query.filter(AIJob.project_id == project_id)
        
        # Get total count
        total = query.count()
        
        # Apply pagination and ordering
        offset = (page - 1) * per_page
        jobs = query.order_by(AIJob.created_at.desc()).offset(offset).limit(per_page).all()
        
        # Convert to response models
        job_responses = [AIJobResponse.from_orm(job) for job in jobs]
        
        # Calculate pagination info
        pages = (total + per_page - 1) // per_page
        has_next = page < pages
        has_prev = page > 1
        
        return PaginatedResponse(
            items=job_responses,
            total=total,
            page=page,
            per_page=per_page,
            pages=pages,
            has_next=has_next,
            has_prev=has_prev
        )
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error("Failed to get AI jobs", error=str(e), user_id=str(current_user.id))
        raise HTTPException(status_code=500, detail="Failed to retrieve AI jobs")


@router.get("/{job_id}", response_model=AIJobResponse)
async def get_ai_job(
    job_id: UUID,
    current_user: AuthUser = Depends(require_auth),
    db: Session = Depends(get_db)
):
    """Get a specific AI job"""
    try:
        job = (
            db.query(AIJob)
            .filter(AIJob.id == job_id, AIJob.user_id == current_user.id)
            .first()
        )
        
        if not job:
            raise HTTPException(status_code=404, detail="AI job not found")
        
        return AIJobResponse.from_orm(job)
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error("Failed to get AI job", error=str(e), job_id=str(job_id))
        raise HTTPException(status_code=500, detail="Failed to retrieve AI job")


@router.post("/{job_id}/cancel", response_model=SuccessResponse)
async def cancel_ai_job(
    job_id: UUID,
    current_user: AuthUser = Depends(require_auth),
    db: Session = Depends(get_db)
):
    """Cancel an AI job if it's still in queue or processing"""
    try:
        job = (
            db.query(AIJob)
            .filter(AIJob.id == job_id, AIJob.user_id == current_user.id)
            .first()
        )
        
        if not job:
            raise HTTPException(status_code=404, detail="AI job not found")
        
        # Check if job can be cancelled
        if job.status not in [JobStatus.QUEUED.value, JobStatus.PROCESSING.value]:
            raise HTTPException(
                status_code=400,
                detail=f"Cannot cancel job with status: {job.status}"
            )
        
        # Update job status
        job.status = JobStatus.CANCELLED.value
        job.completed_at = func.now()
        
        # If job is for article generation, reset article status
        if job.article_id:
            article = db.query(Article).filter(Article.id == job.article_id).first()
            if article and article.status == "GENERATING":
                article.status = "NOT_STARTED"
        
        db.commit()
        
        logger.info(
            "AI job cancelled",
            job_id=str(job_id),
            user_id=str(current_user.id),
            job_type=job.job_type
        )
        
        return SuccessResponse(
            message="AI job cancelled successfully",
            data={"job_id": str(job_id)},
            timestamp=func.extract('epoch', func.now())
        )
        
    except HTTPException:
        raise
    except Exception as e:
        db.rollback()
        logger.error("Failed to cancel AI job", error=str(e), job_id=str(job_id))
        raise HTTPException(status_code=500, detail="Failed to cancel AI job")


@router.post("/{job_id}/retry", response_model=SuccessResponse)
async def retry_ai_job(
    job_id: UUID,
    current_user: AuthUser = Depends(require_auth),
    db: Session = Depends(get_db)
):
    """Retry a failed AI job"""
    try:
        job = (
            db.query(AIJob)
            .filter(AIJob.id == job_id, AIJob.user_id == current_user.id)
            .first()
        )
        
        if not job:
            raise HTTPException(status_code=404, detail="AI job not found")
        
        # Check if job can be retried
        if not job.can_retry:
            raise HTTPException(
                status_code=400,
                detail="Job cannot be retried (either not failed or max attempts reached)"
            )
        
        # Reset job for retry
        job.status = JobStatus.QUEUED.value
        job.error_message = None
        job.started_at = None
        job.completed_at = None
        job.attempts += 1
        
        # If job is for article generation, update article status
        if job.article_id:
            article = db.query(Article).filter(Article.id == job.article_id).first()
            if article:
                article.status = "GENERATING"
        
        db.commit()
        
        logger.info(
            "AI job queued for retry",
            job_id=str(job_id),
            user_id=str(current_user.id),
            attempt=job.attempts
        )
        
        return SuccessResponse(
            message="AI job queued for retry",
            data={"job_id": str(job_id), "attempt": job.attempts},
            timestamp=func.extract('epoch', func.now())
        )
        
    except HTTPException:
        raise
    except Exception as e:
        db.rollback()
        logger.error("Failed to retry AI job", error=str(e), job_id=str(job_id))
        raise HTTPException(status_code=500, detail="Failed to retry AI job")


@router.get("/stats/summary")
async def get_ai_job_stats(
    current_user: AuthUser = Depends(require_auth),
    db: Session = Depends(get_db)
):
    """Get AI job statistics summary for the user"""
    try:
        # Get job counts by status
        status_stats = (
            db.query(AIJob.status, func.count(AIJob.id))
            .filter(AIJob.user_id == current_user.id)
            .group_by(AIJob.status)
            .all()
        )
        
        status_counts = {status: count for status, count in status_stats}
        
        # Get job counts by type
        type_stats = (
            db.query(AIJob.job_type, func.count(AIJob.id))
            .filter(AIJob.user_id == current_user.id)
            .group_by(AIJob.job_type)
            .all()
        )
        
        type_counts = {job_type: count for job_type, count in type_stats}
        
        # Get total jobs
        total_jobs = sum(status_counts.values())
        
        # Calculate success rate
        completed_jobs = status_counts.get(JobStatus.COMPLETED.value, 0)
        failed_jobs = status_counts.get(JobStatus.FAILED.value, 0)
        finished_jobs = completed_jobs + failed_jobs
        
        success_rate = (completed_jobs / finished_jobs * 100) if finished_jobs > 0 else 0
        
        return {
            "total_jobs": total_jobs,
            "status_breakdown": status_counts,
            "type_breakdown": type_counts,
            "success_rate": round(success_rate, 2),
            "active_jobs": status_counts.get(JobStatus.QUEUED.value, 0) + 
                          status_counts.get(JobStatus.PROCESSING.value, 0)
        }
        
    except Exception as e:
        logger.error("Failed to get AI job stats", error=str(e), user_id=str(current_user.id))
        raise HTTPException(status_code=500, detail="Failed to retrieve AI job statistics")
