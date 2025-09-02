"""
Project endpoints for the GEO-Engine API
"""

from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session
from sqlalchemy import func
from typing import List, Optional
from uuid import UUID
import structlog

from ...database import get_db
from ...models.project import Project
from ...models.article import Article, ArticleStatus
from ...schemas.project import (
    ProjectCreate,
    ProjectUpdate,
    ProjectResponse,
    ProjectWithStats,
    GenerateMatrixRequest
)
from ...schemas.article import ArticleResponse
from ...schemas.common import PaginatedResponse, SuccessResponse
from ...core.exceptions import GeoEngineException
from ...auth.dependencies import require_auth, AuthUser

logger = structlog.get_logger(__name__)
router = APIRouter()


@router.get("/", response_model=PaginatedResponse[ProjectWithStats])
async def get_projects(
    page: int = Query(1, ge=1, description="Page number"),
    per_page: int = Query(10, ge=1, le=100, description="Items per page"),
    current_user: AuthUser = Depends(require_auth),
    db: Session = Depends(get_db)
):
    """Get all projects for the authenticated user with statistics"""
    user_id = current_user.id

    try:
        # Calculate offset
        offset = (page - 1) * per_page

        # Get projects with article counts
        projects_query = (
            db.query(Project)
            .filter(Project.user_id == user_id)
            .offset(offset)
            .limit(per_page)
        )

        projects = projects_query.all()

        # Get total count
        total = db.query(Project).filter(Project.user_id == user_id).count()

        # Build response with statistics
        project_stats = []
        for project in projects:
            # Get article statistics
            total_articles = project.articles_count
            approved_articles = project.approved_count
            pending_review = project.pending_review_count
            generating = project.generating_count
            progress_percentage = project.progress_percentage

            project_data = ProjectWithStats(
                id=project.id,
                user_id=project.user_id,
                name=project.name,
                content_pillars=project.content_pillars,
                total_articles_goal=project.total_articles_goal,
                target_audience=project.target_audience,
                industry=project.industry,
                brand_voice=project.brand_voice,
                created_at=project.created_at,
                updated_at=project.updated_at,
                total_articles=total_articles,
                approved_articles=approved_articles,
                pending_review=pending_review,
                generating=generating,
                progress_percentage=progress_percentage
            )
            project_stats.append(project_data)

        # Calculate pagination info
        pages = (total + per_page - 1) // per_page
        has_next = page < pages
        has_prev = page > 1

        return PaginatedResponse(
            items=project_stats,
            total=total,
            page=page,
            per_page=per_page,
            pages=pages,
            has_next=has_next,
            has_prev=has_prev
        )

    except Exception as e:
        logger.error("Failed to get projects", error=str(e), user_id=str(user_id))
        raise HTTPException(status_code=500, detail="Failed to retrieve projects")


@router.post("/", response_model=ProjectResponse, status_code=201)
async def create_project(
    project_data: ProjectCreate,
    current_user: AuthUser = Depends(require_auth),
    db: Session = Depends(get_db)
):
    """Create a new project"""
    user_id = current_user.id

    try:
        # Check if project name already exists for this user
        existing_project = (
            db.query(Project)
            .filter(Project.user_id == user_id, Project.name == project_data.name)
            .first()
        )

        if existing_project:
            raise HTTPException(
                status_code=400,
                detail=f"Project with name '{project_data.name}' already exists"
            )

        # Create new project
        new_project = Project(
            user_id=user_id,
            name=project_data.name,
            content_pillars=project_data.content_pillars,
            total_articles_goal=project_data.total_articles_goal,
            target_audience=project_data.target_audience,
            industry=project_data.industry,
            brand_voice=project_data.brand_voice
        )

        db.add(new_project)
        db.commit()
        db.refresh(new_project)

        logger.info(
            "Project created successfully",
            project_id=str(new_project.id),
            user_id=str(user_id),
            name=project_data.name
        )

        return ProjectResponse.from_orm(new_project)

    except HTTPException:
        raise
    except Exception as e:
        db.rollback()
        logger.error("Failed to create project", error=str(e), user_id=str(user_id))
        raise HTTPException(status_code=500, detail="Failed to create project")


@router.get("/{project_id}", response_model=ProjectWithStats)
async def get_project(
    project_id: UUID,
    current_user: AuthUser = Depends(require_auth),
    db: Session = Depends(get_db)
):
    """Get a specific project with statistics"""
    user_id = current_user.id

    try:
        project = (
            db.query(Project)
            .filter(Project.id == project_id, Project.user_id == user_id)
            .first()
        )

        if not project:
            raise HTTPException(status_code=404, detail="Project not found")

        # Get article statistics
        total_articles = project.articles_count
        approved_articles = project.approved_count
        pending_review = project.pending_review_count
        generating = project.generating_count
        progress_percentage = project.progress_percentage

        return ProjectWithStats(
            id=project.id,
            user_id=project.user_id,
            name=project.name,
            content_pillars=project.content_pillars,
            total_articles_goal=project.total_articles_goal,
            target_audience=project.target_audience,
            industry=project.industry,
            brand_voice=project.brand_voice,
            created_at=project.created_at,
            updated_at=project.updated_at,
            total_articles=total_articles,
            approved_articles=approved_articles,
            pending_review=pending_review,
            generating=generating,
            progress_percentage=progress_percentage
        )

    except HTTPException:
        raise
    except Exception as e:
        logger.error("Failed to get project", error=str(e), project_id=str(project_id))
        raise HTTPException(status_code=500, detail="Failed to retrieve project")


@router.put("/{project_id}", response_model=ProjectResponse)
async def update_project(
    project_id: UUID,
    project_data: ProjectUpdate,
    current_user: AuthUser = Depends(require_auth),
    db: Session = Depends(get_db)
):
    """Update a project"""
    user_id = current_user.id

    try:
        project = (
            db.query(Project)
            .filter(Project.id == project_id, Project.user_id == user_id)
            .first()
        )

        if not project:
            raise HTTPException(status_code=404, detail="Project not found")

        # Check if new name conflicts with existing projects
        if project_data.name and project_data.name != project.name:
            existing_project = (
                db.query(Project)
                .filter(
                    Project.user_id == user_id,
                    Project.name == project_data.name,
                    Project.id != project_id
                )
                .first()
            )

            if existing_project:
                raise HTTPException(
                    status_code=400,
                    detail=f"Project with name '{project_data.name}' already exists"
                )

        # Update fields
        update_data = project_data.dict(exclude_unset=True)
        for field, value in update_data.items():
            setattr(project, field, value)

        db.commit()
        db.refresh(project)

        logger.info(
            "Project updated successfully",
            project_id=str(project_id),
            user_id=str(user_id)
        )

        return ProjectResponse.from_orm(project)

    except HTTPException:
        raise
    except Exception as e:
        db.rollback()
        logger.error("Failed to update project", error=str(e), project_id=str(project_id))
        raise HTTPException(status_code=500, detail="Failed to update project")


@router.delete("/{project_id}", response_model=SuccessResponse)
async def delete_project(
    project_id: UUID,
    current_user: AuthUser = Depends(require_auth),
    db: Session = Depends(get_db)
):
    """Delete a project and all its articles"""
    user_id = current_user.id

    try:
        project = (
            db.query(Project)
            .filter(Project.id == project_id, Project.user_id == user_id)
            .first()
        )

        if not project:
            raise HTTPException(status_code=404, detail="Project not found")

        project_name = project.name

        # Delete project (articles will be deleted via cascade)
        db.delete(project)
        db.commit()

        logger.info(
            "Project deleted successfully",
            project_id=str(project_id),
            user_id=str(user_id),
            name=project_name
        )

        return SuccessResponse(
            message=f"Project '{project_name}' deleted successfully",
            timestamp=func.extract('epoch', func.now())
        )

    except HTTPException:
        raise
    except Exception as e:
        db.rollback()
        logger.error("Failed to delete project", error=str(e), project_id=str(project_id))
        raise HTTPException(status_code=500, detail="Failed to delete project")


@router.get("/{project_id}/articles", response_model=PaginatedResponse[ArticleResponse])
async def get_project_articles(
    project_id: UUID,
    page: int = Query(1, ge=1, description="Page number"),
    per_page: int = Query(20, ge=1, le=100, description="Items per page"),
    status: Optional[ArticleStatus] = Query(None, description="Filter by article status"),
    pillar: Optional[str] = Query(None, description="Filter by content pillar"),
    current_user: AuthUser = Depends(require_auth),
    db: Session = Depends(get_db)
):
    """Get all articles for a project with optional filtering"""
    user_id = current_user.id

    try:
        # Verify project exists and belongs to user
        project = (
            db.query(Project)
            .filter(Project.id == project_id, Project.user_id == user_id)
            .first()
        )

        if not project:
            raise HTTPException(status_code=404, detail="Project not found")

        # Build query with filters
        query = db.query(Article).filter(Article.project_id == project_id)

        if status:
            query = query.filter(Article.status == status.value)

        if pillar:
            query = query.filter(Article.pillar == pillar)

        # Get total count
        total = query.count()

        # Apply pagination
        offset = (page - 1) * per_page
        articles = query.offset(offset).limit(per_page).all()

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
        logger.error("Failed to get project articles", error=str(e), project_id=str(project_id))
        raise HTTPException(status_code=500, detail="Failed to retrieve articles")


@router.post("/{project_id}/generate-matrix", response_model=SuccessResponse)
async def generate_article_matrix(
    project_id: UUID,
    request_data: GenerateMatrixRequest,
    current_user: AuthUser = Depends(require_auth),
    db: Session = Depends(get_db)
):
    """Generate article matrix for a project using AI"""
    user_id = current_user.id

    try:
        # Verify project exists and belongs to user
        project = (
            db.query(Project)
            .filter(Project.id == project_id, Project.user_id == user_id)
            .first()
        )

        if not project:
            raise HTTPException(status_code=404, detail="Project not found")

        # TODO: Implement AI job creation for matrix generation
        # This would create an AI job that gets processed by the AI worker
        # For now, return a placeholder response

        logger.info(
            "Article matrix generation requested",
            project_id=str(project_id),
            user_id=str(user_id),
            additional_context=request_data.additional_context
        )

        return SuccessResponse(
            message="Article matrix generation has been queued. You will be notified when it's complete.",
            data={"project_id": str(project_id), "status": "queued"},
            timestamp=func.extract('epoch', func.now())
        )

    except HTTPException:
        raise
    except Exception as e:
        logger.error("Failed to generate article matrix", error=str(e), project_id=str(project_id))
        raise HTTPException(status_code=500, detail="Failed to generate article matrix")
