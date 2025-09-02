"""
Database service for the AI Worker
Handles all database operations using Supabase
"""

from typing import Dict, Any, List, Optional
import structlog
from supabase import create_client, Client
from datetime import datetime, timezone

from src.core.config import worker_settings

logger = structlog.get_logger()

class DatabaseService:
    """Handles database operations for the AI Worker using Supabase"""

    def __init__(self):
        """Initialize Supabase client"""
        self.supabase: Client = create_client(
            worker_settings.supabase_url,
            worker_settings.supabase_service_key
        )
        logger.info("Database service initialized with Supabase")

    async def get_article(self, article_id: str) -> Optional[Dict[str, Any]]:
        """Get article by ID"""
        try:
            logger.debug("Getting article", article_id=article_id)

            response = self.supabase.table('articles').select('*').eq('id', article_id).execute()

            if response.data:
                article = response.data[0]
                logger.debug("Article retrieved successfully", article_id=article_id)
                return article
            else:
                logger.warning("Article not found", article_id=article_id)
                return None

        except Exception as e:
            logger.error("Failed to get article", article_id=article_id, error=str(e))
            raise

    async def get_project(self, project_id: str) -> Optional[Dict[str, Any]]:
        """Get project by ID with content pillars"""
        try:
            logger.debug("Getting project", project_id=project_id)

            response = self.supabase.table('projects').select('*').eq('id', project_id).execute()

            if response.data:
                project = response.data[0]
                logger.debug("Project retrieved successfully", project_id=project_id)
                return project
            else:
                logger.warning("Project not found", project_id=project_id)
                return None

        except Exception as e:
            logger.error("Failed to get project", project_id=project_id, error=str(e))
            raise

    async def update_article(self, article_id: str, **updates) -> bool:
        """Update article with new data"""
        try:
            logger.debug("Updating article", article_id=article_id, updates=list(updates.keys()))

            # Add updated timestamp
            updates['updated_at'] = datetime.now(timezone.utc).isoformat()

            response = self.supabase.table('articles').update(updates).eq('id', article_id).execute()

            if response.data:
                logger.info("Article updated successfully", article_id=article_id)
                return True
            else:
                logger.warning("Article update failed - no data returned", article_id=article_id)
                return False

        except Exception as e:
            logger.error("Failed to update article", article_id=article_id, error=str(e))
            raise

    async def create_article(self, article_data: Dict[str, Any]) -> Optional[str]:
        """Create a new article"""
        try:
            logger.debug("Creating new article", title=article_data.get('title'))

            # Add timestamps
            now = datetime.now(timezone.utc).isoformat()
            article_data['created_at'] = now
            article_data['updated_at'] = now

            response = self.supabase.table('articles').insert(article_data).execute()

            if response.data:
                article_id = response.data[0]['id']
                logger.info("Article created successfully", article_id=article_id)
                return article_id
            else:
                logger.error("Failed to create article - no data returned")
                return None

        except Exception as e:
            logger.error("Failed to create article", error=str(e))
            raise

    async def get_ai_job(self, job_id: str) -> Optional[Dict[str, Any]]:
        """Get AI job by ID"""
        try:
            logger.debug("Getting AI job", job_id=job_id)

            response = self.supabase.table('ai_jobs').select('*').eq('id', job_id).execute()

            if response.data:
                job = response.data[0]
                logger.debug("AI job retrieved successfully", job_id=job_id)
                return job
            else:
                logger.warning("AI job not found", job_id=job_id)
                return None

        except Exception as e:
            logger.error("Failed to get AI job", job_id=job_id, error=str(e))
            raise

    async def update_ai_job(self, job_id: str, **updates) -> bool:
        """Update AI job with new data"""
        try:
            logger.debug("Updating AI job", job_id=job_id, updates=list(updates.keys()))

            # Add updated timestamp
            updates['updated_at'] = datetime.now(timezone.utc).isoformat()

            response = self.supabase.table('ai_jobs').update(updates).eq('id', job_id).execute()

            if response.data:
                logger.info("AI job updated successfully", job_id=job_id)
                return True
            else:
                logger.warning("AI job update failed - no data returned", job_id=job_id)
                return False

        except Exception as e:
            logger.error("Failed to update AI job", job_id=job_id, error=str(e))
            raise

    async def get_content_matrix(self, project_id: str) -> List[Dict[str, Any]]:
        """Get content matrix for a project"""
        try:
            logger.debug("Getting content matrix", project_id=project_id)

            response = self.supabase.table('content_matrix').select('*').eq('project_id', project_id).execute()

            matrix_items = response.data or []
            logger.debug("Content matrix retrieved", project_id=project_id, items_count=len(matrix_items))
            return matrix_items

        except Exception as e:
            logger.error("Failed to get content matrix", project_id=project_id, error=str(e))
            raise

    async def create_content_matrix_item(self, matrix_data: Dict[str, Any]) -> Optional[str]:
        """Create a new content matrix item"""
        try:
            logger.debug("Creating content matrix item", project_id=matrix_data.get('project_id'))

            # Add timestamps
            now = datetime.now(timezone.utc).isoformat()
            matrix_data['created_at'] = now
            matrix_data['updated_at'] = now

            response = self.supabase.table('content_matrix').insert(matrix_data).execute()

            if response.data:
                item_id = response.data[0]['id']
                logger.info("Content matrix item created successfully", item_id=item_id)
                return item_id
            else:
                logger.error("Failed to create content matrix item - no data returned")
                return None

        except Exception as e:
            logger.error("Failed to create content matrix item", error=str(e))
            raise

    async def close(self):
        """Close the database service connection"""
        logger.debug("Closing database service")
        # Supabase client doesn't need explicit closing
        pass
