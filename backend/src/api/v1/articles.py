"""
Article endpoints for the GEO-Engine API
"""

from fastapi import APIRouter, Depends, HTTPException, Query, Response
from sqlalchemy.orm import Session
from sqlalchemy import func, and_
from typing import List, Optional
from uuid import UUID
import structlog

from ...database import get_db
from ...models.project import Project
from ...models.article import Article, ArticleStatus
from ...models.ai_job import AIJob, JobType, JobStatus
from ...schemas.article import (
    ArticleCreate,
    ArticleUpdate,
    ArticleResponse,
    ArticleStatusUpdate,
    GenerateDraftsRequest,
    RevisionRequest,
    ExportArticlesRequest
)
from ...schemas.common import PaginatedResponse, SuccessResponse
from ...auth.dependencies import require_auth, AuthUser
from ...core.exceptions import GeoEngineException

logger = structlog.get_logger(__name__)
router = APIRouter()


@router.post("/", response_model=ArticleResponse, status_code=201)
async def create_article(
    article_data: ArticleCreate,
    current_user: AuthUser = Depends(require_auth),
    db: Session = Depends(get_db)
):
    """Create a new article"""
    try:
        # Verify project exists and belongs to user
        project = (
            db.query(Project)
            .filter(Project.id == article_data.project_id, Project.user_id == current_user.id)
            .first()
        )

        if not project:
            raise HTTPException(status_code=404, detail="Project not found")

        # Create new article
        new_article = Article(
            project_id=article_data.project_id,
            user_id=current_user.id,
            title=article_data.title,
            pillar=article_data.pillar,
            meta_description=article_data.meta_description,
            target_keywords=article_data.target_keywords,
            search_intent=article_data.search_intent,
            difficulty_level=article_data.difficulty_level.value if article_data.difficulty_level else None,
            priority_score=article_data.priority_score
        )

        db.add(new_article)
        db.commit()
        db.refresh(new_article)

        logger.info(
            "Article created successfully",
            article_id=str(new_article.id),
            user_id=str(current_user.id),
            title=article_data.title
        )

        return ArticleResponse.from_orm(new_article)

    except Exception as e:
        db.rollback()
        logger.error("Failed to create article", error=str(e), user_id=str(current_user.id))
        raise HTTPException(status_code=500, detail="Failed to create article")


@router.get("/", response_model=PaginatedResponse[ArticleResponse])
async def get_articles(
    page: int = Query(1, ge=1, description="Page number"),
    per_page: int = Query(20, ge=1, le=100, description="Items per page"),
    status: Optional[ArticleStatus] = Query(None, description="Filter by article status"),
    pillar: Optional[str] = Query(None, description="Filter by content pillar"),
    project_id: Optional[UUID] = Query(None, description="Filter by project ID"),
    current_user: AuthUser = Depends(require_auth),
    db: Session = Depends(get_db)
):
    """Get all articles for the authenticated user with optional filtering"""
    try:
        # Build query with filters
        query = db.query(Article).filter(Article.user_id == current_user.id)

        if status:
            query = query.filter(Article.status == status.value)

        if pillar:
            query = query.filter(Article.pillar == pillar)

        if project_id:
            # Verify project belongs to user
            project = db.query(Project).filter(
                Project.id == project_id,
                Project.user_id == current_user.id
            ).first()

            if not project:
                raise HTTPException(status_code=404, detail="Project not found")

            query = query.filter(Article.project_id == project_id)

        # Get total count
        total = query.count()

        # Apply pagination and ordering
        offset = (page - 1) * per_page
        articles = query.order_by(Article.updated_at.desc()).offset(offset).limit(per_page).all()

        # Convert to response models
        article_responses = [ArticleResponse.from_orm(article) for article in articles]

        # Calculate pagination info
        pages = (total + per_page - 1) // per_page
        has_next = page < pages
        has_prev = page > 1

        return PaginatedResponse(
            items=article_responses,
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
        logger.error("Failed to get articles", error=str(e), user_id=str(current_user.id))
        raise HTTPException(status_code=500, detail="Failed to retrieve articles")


@router.get("/{article_id}", response_model=ArticleResponse)
async def get_article(
    article_id: UUID,
    current_user: AuthUser = Depends(require_auth),
    db: Session = Depends(get_db)
):
    """Get a specific article"""
    try:
        article = (
            db.query(Article)
            .filter(Article.id == article_id, Article.user_id == current_user.id)
            .first()
        )

        if not article:
            raise HTTPException(status_code=404, detail="Article not found")

        return ArticleResponse.from_orm(article)

    except HTTPException:
        raise
    except Exception as e:
        logger.error("Failed to get article", error=str(e), article_id=str(article_id))
        raise HTTPException(status_code=500, detail="Failed to retrieve article")


@router.put("/{article_id}", response_model=ArticleResponse)
async def update_article(
    article_id: UUID,
    article_data: ArticleUpdate,
    current_user: AuthUser = Depends(require_auth),
    db: Session = Depends(get_db)
):
    """Update an article"""
    try:
        article = (
            db.query(Article)
            .filter(Article.id == article_id, Article.user_id == current_user.id)
            .first()
        )

        if not article:
            raise HTTPException(status_code=404, detail="Article not found")

        # Update fields
        update_data = article_data.dict(exclude_unset=True)
        for field, value in update_data.items():
            if field == "difficulty_level" and value:
                setattr(article, field, value.value)
            else:
                setattr(article, field, value)

        # Update word count if draft_content is provided
        if article_data.draft_content is not None:
            article.word_count = len(article_data.draft_content.split()) if article_data.draft_content else 0

        db.commit()
        db.refresh(article)

        logger.info(
            "Article updated successfully",
            article_id=str(article_id),
            user_id=str(current_user.id)
        )

        return ArticleResponse.from_orm(article)

    except HTTPException:
        raise
    except Exception as e:
        db.rollback()
        logger.error("Failed to update article", error=str(e), article_id=str(article_id))
        raise HTTPException(status_code=500, detail="Failed to update article")


@router.delete("/{article_id}", response_model=SuccessResponse)
async def delete_article(
    article_id: UUID,
    current_user: AuthUser = Depends(require_auth),
    db: Session = Depends(get_db)
):
    """Delete an article"""
    try:
        article = (
            db.query(Article)
            .filter(Article.id == article_id, Article.user_id == current_user.id)
            .first()
        )

        if not article:
            raise HTTPException(status_code=404, detail="Article not found")

        article_title = article.title

        # Delete article (AI jobs will be deleted via cascade)
        db.delete(article)
        db.commit()

        logger.info(
            "Article deleted successfully",
            article_id=str(article_id),
            user_id=str(current_user.id),
            title=article_title
        )

        return SuccessResponse(
            message=f"Article '{article_title}' deleted successfully",
            timestamp=func.extract('epoch', func.now())
        )

    except HTTPException:
        raise
    except Exception as e:
        db.rollback()
        logger.error("Failed to delete article", error=str(e), article_id=str(article_id))
        raise HTTPException(status_code=500, detail="Failed to delete article")


@router.put("/{article_id}/status", response_model=ArticleResponse)
async def update_article_status(
    article_id: UUID,
    status_data: ArticleStatusUpdate,
    current_user: AuthUser = Depends(require_auth),
    db: Session = Depends(get_db)
):
    """Update article status with optional feedback"""
    try:
        article = (
            db.query(Article)
            .filter(Article.id == article_id, Article.user_id == current_user.id)
            .first()
        )

        if not article:
            raise HTTPException(status_code=404, detail="Article not found")

        old_status = article.status
        article.status = status_data.status.value

        # Handle status-specific logic
        if status_data.status == ArticleStatus.REJECTED and status_data.feedback:
            # Store feedback for rejected articles (could be in a separate feedback table)
            logger.info(
                "Article rejected with feedback",
                article_id=str(article_id),
                feedback=status_data.feedback
            )

        db.commit()
        db.refresh(article)

        logger.info(
            "Article status updated",
            article_id=str(article_id),
            user_id=str(current_user.id),
            old_status=old_status,
            new_status=status_data.status.value
        )

        return ArticleResponse.from_orm(article)

    except HTTPException:
        raise
    except Exception as e:
        db.rollback()
        logger.error("Failed to update article status", error=str(e), article_id=str(article_id))
        raise HTTPException(status_code=500, detail="Failed to update article status")


@router.post("/generate-drafts", response_model=SuccessResponse)
async def generate_drafts(
    request_data: GenerateDraftsRequest,
    current_user: AuthUser = Depends(require_auth),
    db: Session = Depends(get_db)
):
    """Generate drafts for multiple articles using AI"""
    try:
        # Verify all articles belong to the user and can be generated
        articles = (
            db.query(Article)
            .filter(
                Article.id.in_(request_data.article_ids),
                Article.user_id == current_user.id
            )
            .all()
        )

        if len(articles) != len(request_data.article_ids):
            raise HTTPException(status_code=404, detail="One or more articles not found")

        # Check if articles can be generated
        invalid_articles = [
            article for article in articles
            if not article.can_generate
        ]

        if invalid_articles:
            invalid_titles = [article.title for article in invalid_articles]
            raise HTTPException(
                status_code=400,
                detail=f"Articles cannot be generated: {', '.join(invalid_titles)}"
            )

        # Create AI jobs for each article
        jobs_created = 0
        for article in articles:
            # Update article status to GENERATING
            article.status = ArticleStatus.GENERATING.value

            # Create AI job
            ai_job = AIJob(
                user_id=current_user.id,
                project_id=article.project_id,
                article_id=article.id,
                job_type=JobType.GENERATE_DRAFT.value,
                input_data={
                    "title": article.title,
                    "pillar": article.pillar,
                    "target_keywords": article.target_keywords,
                    "search_intent": article.search_intent,
                    "additional_instructions": request_data.additional_instructions,
                    "tone": request_data.tone,
                    "word_count_target": request_data.word_count_target
                }
            )

            db.add(ai_job)
            jobs_created += 1

        db.commit()

        logger.info(
            "Draft generation jobs created",
            user_id=str(current_user.id),
            article_count=len(articles),
            jobs_created=jobs_created
        )

        return SuccessResponse(
            message=f"Draft generation queued for {jobs_created} articles",
            data={"jobs_created": jobs_created, "article_ids": [str(a.id) for a in articles]},
            timestamp=func.extract('epoch', func.now())
        )

    except HTTPException:
        raise
    except Exception as e:
        db.rollback()
        logger.error("Failed to generate drafts", error=str(e), user_id=str(current_user.id))
        raise HTTPException(status_code=500, detail="Failed to queue draft generation")


@router.post("/{article_id}/request-revision", response_model=SuccessResponse)
async def request_revision(
    article_id: UUID,
    revision_data: RevisionRequest,
    current_user: AuthUser = Depends(require_auth),
    db: Session = Depends(get_db)
):
    """Request AI revision for an article"""
    try:
        article = (
            db.query(Article)
            .filter(Article.id == article_id, Article.user_id == current_user.id)
            .first()
        )

        if not article:
            raise HTTPException(status_code=404, detail="Article not found")

        # Check if article has content to revise
        if not article.draft_content:
            raise HTTPException(
                status_code=400,
                detail="Article must have draft content to request revision"
            )

        # Update article status to GENERATING
        article.status = ArticleStatus.GENERATING.value

        # Create AI job for revision
        ai_job = AIJob(
            user_id=current_user.id,
            project_id=article.project_id,
            article_id=article.id,
            job_type=JobType.REVISE_ARTICLE.value,
            input_data={
                "current_content": article.draft_content,
                "feedback": revision_data.feedback,
                "revision_type": revision_data.revision_type,
                "priority": revision_data.priority,
                "title": article.title,
                "pillar": article.pillar
            }
        )

        db.add(ai_job)
        db.commit()

        logger.info(
            "Article revision requested",
            article_id=str(article_id),
            user_id=str(current_user.id),
            revision_type=revision_data.revision_type
        )

        return SuccessResponse(
            message="Article revision has been queued",
            data={"article_id": str(article_id), "job_id": str(ai_job.id)},
            timestamp=func.extract('epoch', func.now())
        )

    except HTTPException:
        raise
    except Exception as e:
        db.rollback()
        logger.error("Failed to request revision", error=str(e), article_id=str(article_id))
        raise HTTPException(status_code=500, detail="Failed to request revision")


@router.post("/export")
async def export_articles(
    export_data: ExportArticlesRequest,
    current_user: AuthUser = Depends(require_auth),
    db: Session = Depends(get_db)
):
    """Export approved articles in various formats"""
    try:
        # Build query for articles to export
        query = db.query(Article).filter(Article.user_id == current_user.id)

        if export_data.article_ids:
            # Export specific articles
            query = query.filter(Article.id.in_(export_data.article_ids))
        else:
            # Export all approved articles
            query = query.filter(Article.status == ArticleStatus.APPROVED.value)

        articles = query.all()

        if not articles:
            raise HTTPException(status_code=404, detail="No articles found for export")

        # For now, return a simple response
        # In a real implementation, you would generate the actual export file
        export_data_response = []

        for article in articles:
            article_data = {
                "title": article.title,
                "pillar": article.pillar,
                "content": article.draft_content,
                "status": article.status,
                "word_count": article.word_count,
                "created_at": article.created_at.isoformat() if article.created_at else None,
                "updated_at": article.updated_at.isoformat() if article.updated_at else None
            }

            if export_data.include_metadata:
                article_data.update({
                    "meta_description": article.meta_description,
                    "target_keywords": article.target_keywords,
                    "search_intent": article.search_intent,
                    "difficulty_level": article.difficulty_level,
                    "priority_score": article.priority_score
                })

            export_data_response.append(article_data)

        logger.info(
            "Articles exported",
            user_id=str(current_user.id),
            article_count=len(articles),
            format=export_data.format
        )

        # Return the data directly for now
        # In production, you might want to generate a file and return a download URL
        return {
            "message": f"Successfully exported {len(articles)} articles",
            "format": export_data.format,
            "article_count": len(articles),
            "data": export_data_response,
            "timestamp": func.extract('epoch', func.now())
        }

    except HTTPException:
        raise
    except Exception as e:
        logger.error("Failed to export articles", error=str(e), user_id=str(current_user.id))
        raise HTTPException(status_code=500, detail="Failed to export articles")


@router.get("/stats/summary")
async def get_article_stats(
    current_user: AuthUser = Depends(require_auth),
    db: Session = Depends(get_db)
):
    """Get article statistics summary for the user"""
    try:
        # Get article counts by status
        stats = (
            db.query(Article.status, func.count(Article.id))
            .filter(Article.user_id == current_user.id)
            .group_by(Article.status)
            .all()
        )

        # Convert to dictionary
        status_counts = {status: count for status, count in stats}

        # Get total articles
        total_articles = sum(status_counts.values())

        # Get articles by pillar
        pillar_stats = (
            db.query(Article.pillar, func.count(Article.id))
            .filter(Article.user_id == current_user.id)
            .group_by(Article.pillar)
            .all()
        )

        pillar_counts = {pillar: count for pillar, count in pillar_stats}

        return {
            "total_articles": total_articles,
            "status_breakdown": status_counts,
            "pillar_breakdown": pillar_counts,
            "completion_rate": (
                status_counts.get(ArticleStatus.APPROVED.value, 0) / total_articles * 100
                if total_articles > 0 else 0
            )
        }

    except Exception as e:
        logger.error("Failed to get article stats", error=str(e), user_id=str(current_user.id))
        raise HTTPException(status_code=500, detail="Failed to retrieve article statistics")
