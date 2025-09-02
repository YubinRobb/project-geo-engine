"""
Job processor for handling AI content generation tasks
Handles routing and processing of different AI job types
"""

import json
from typing import Dict, Any, Optional, List
from enum import Enum
import structlog

from src.services.database import DatabaseService
from src.ai.llm_client import deepseek_client

logger = structlog.get_logger()

class JobType(Enum):
    """Supported AI job types"""
    GENERATE_DRAFT = "generate_draft"
    REVISE_ARTICLE = "revise_article"
    GENERATE_MATRIX = "generate_matrix"
    GENERATE_TITLE = "generate_title"

class JobProcessor:
    """Processes AI content generation jobs from SQS messages"""

    def __init__(self):
        self.db_service = DatabaseService()
        self.handlers = {
            JobType.GENERATE_DRAFT: self._handle_generate_draft,
            JobType.REVISE_ARTICLE: self._handle_revise_article,
            JobType.GENERATE_MATRIX: self._handle_generate_matrix,
            JobType.GENERATE_TITLE: self._handle_generate_title,
        }
        logger.info("Job processor initialized with handlers", handlers=list(self.handlers.keys()))

    async def process_message(self, message: Dict[str, Any]) -> Dict[str, Any]:
        """Process a single SQS message"""
        try:
            # Parse message body
            body = json.loads(message.get('Body', '{}'))
            job_type_str = body.get('job_type')
            job_id = body.get('job_id')

            logger.info(
                "Processing job",
                job_type=job_type_str,
                job_id=job_id,
                message_id=message.get('MessageId')
            )

            # Validate job type
            try:
                job_type = JobType(job_type_str)
            except ValueError:
                raise ValueError(f"Unsupported job type: {job_type_str}")

            # Update job status to processing
            if job_id:
                await self.db_service.update_ai_job(
                    job_id,
                    status='processing',
                    started_at=json.dumps({'timestamp': 'now'})
                )

            # Route to appropriate handler
            handler = self.handlers.get(job_type)
            if not handler:
                raise ValueError(f"No handler found for job type: {job_type}")

            # Process the job
            result = await handler(body)

            # Update job status to completed
            if job_id:
                await self.db_service.update_ai_job(
                    job_id,
                    status='completed',
                    completed_at=json.dumps({'timestamp': 'now'}),
                    result=json.dumps(result)
                )

            logger.info(
                "Job processed successfully",
                job_type=job_type_str,
                job_id=job_id,
                message_id=message.get('MessageId')
            )

            return {
                'job_type': job_type_str,
                'job_id': job_id,
                'status': 'completed',
                'result': result
            }

        except Exception as e:
            # Update job status to failed
            if 'job_id' in locals() and job_id:
                try:
                    await self.db_service.update_ai_job(
                        job_id,
                        status='failed',
                        error_message=str(e),
                        failed_at=json.dumps({'timestamp': 'now'})
                    )
                except Exception as db_error:
                    logger.error("Failed to update job status to failed", error=str(db_error))

            logger.error(
                "Failed to process message",
                error=str(e),
                job_type=locals().get('job_type_str'),
                job_id=locals().get('job_id'),
                message_id=message.get('MessageId')
            )
            raise

    async def _handle_generate_draft(self, job_data: Dict[str, Any]) -> Dict[str, Any]:
        """Handle article draft generation job"""
        try:
            article_id = job_data.get('article_id')
            project_id = job_data.get('project_id')

            if not article_id or not project_id:
                raise ValueError("Missing required fields: article_id or project_id")

            # Get article and project data
            article = await self.db_service.get_article(article_id)
            project = await self.db_service.get_project(project_id)

            if not article:
                raise ValueError(f"Article not found: {article_id}")
            if not project:
                raise ValueError(f"Project not found: {project_id}")

            # Extract content pillars from project
            content_pillars = project.get('content_pillars', [])
            if isinstance(content_pillars, str):
                content_pillars = json.loads(content_pillars)

            # Generate article draft
            draft_result = await deepseek_client.generate_article_draft(
                project_name=project.get('name', 'Unknown Project'),
                content_pillars=content_pillars,
                article_title=article.get('title', 'Untitled'),
                target_audience=project.get('target_audience'),
                brand_voice=project.get('brand_voice')
            )

            # Update article with generated content
            await self.db_service.update_article(
                article_id,
                content=draft_result['content'],
                meta_description=draft_result['meta_description'],
                word_count=draft_result['word_count'],
                status='draft',
                pillar=draft_result['pillar']
            )

            logger.info(
                "Article draft generated successfully",
                article_id=article_id,
                word_count=draft_result['word_count']
            )

            return {
                'article_id': article_id,
                'word_count': draft_result['word_count'],
                'status': 'draft_generated'
            }

        except Exception as e:
            logger.error("Failed to generate article draft", error=str(e))
            raise

    async def _handle_revise_article(self, job_data: Dict[str, Any]) -> Dict[str, Any]:
        """Handle article revision job"""
        try:
            article_id = job_data.get('article_id')
            revision_feedback = job_data.get('revision_feedback')

            if not article_id or not revision_feedback:
                raise ValueError("Missing required fields: article_id or revision_feedback")

            # Get article data
            article = await self.db_service.get_article(article_id)
            if not article:
                raise ValueError(f"Article not found: {article_id}")

            # Get project for content pillars
            project = await self.db_service.get_project(article.get('project_id'))
            content_pillars = []
            if project:
                content_pillars = project.get('content_pillars', [])
                if isinstance(content_pillars, str):
                    content_pillars = json.loads(content_pillars)

            # Revise the article
            revised_content = await deepseek_client.revise_article(
                original_content=article.get('content', ''),
                revision_feedback=revision_feedback,
                article_title=article.get('title', 'Untitled'),
                content_pillars=content_pillars
            )

            # Update article with revised content
            word_count = len(revised_content.split())
            await self.db_service.update_article(
                article_id,
                content=revised_content,
                word_count=word_count,
                status='revised'
            )

            logger.info(
                "Article revised successfully",
                article_id=article_id,
                word_count=word_count
            )

            return {
                'article_id': article_id,
                'word_count': word_count,
                'status': 'revised'
            }

        except Exception as e:
            logger.error("Failed to revise article", error=str(e))
            raise

    async def _handle_generate_matrix(self, job_data: Dict[str, Any]) -> Dict[str, Any]:
        """Handle content matrix generation job"""
        try:
            project_id = job_data.get('project_id')

            if not project_id:
                raise ValueError("Missing required field: project_id")

            # Get project data
            project = await self.db_service.get_project(project_id)
            if not project:
                raise ValueError(f"Project not found: {project_id}")

            # Extract content pillars
            content_pillars = project.get('content_pillars', [])
            if isinstance(content_pillars, str):
                content_pillars = json.loads(content_pillars)

            # Generate content matrix using DeepSeek
            matrix_prompt = f"""Generate a comprehensive content matrix for the project "{project.get('name', 'Unknown Project')}".

Content Pillars: {', '.join(content_pillars)}
Target Audience: {project.get('target_audience', 'General audience')}

Create 20 article titles that:
1. Cover all content pillars evenly
2. Are SEO-optimized and engaging
3. Address different aspects of each pillar
4. Appeal to the target audience
5. Are suitable for AI-optimized content (GEO)

Format your response as a JSON array of objects with this structure:
[
  {{
    "title": "Article Title Here",
    "pillar": "Content Pillar Name",
    "description": "Brief description of what the article will cover",
    "priority": "high|medium|low"
  }}
]

Ensure variety in topics and angles while maintaining relevance to the content pillars."""

            system_prompt = "You are an expert content strategist specializing in creating comprehensive content matrices for AI-optimized content strategies."

            response = await deepseek_client.generate_content(system_prompt, matrix_prompt)

            # Parse the JSON response
            try:
                matrix_items = json.loads(response)
            except json.JSONDecodeError:
                # If JSON parsing fails, create a fallback structure
                logger.warning("Failed to parse matrix JSON, creating fallback")
                matrix_items = [
                    {
                        "title": f"Generated Article {i+1}",
                        "pillar": content_pillars[i % len(content_pillars)] if content_pillars else "General",
                        "description": "AI-generated article content",
                        "priority": "medium"
                    }
                    for i in range(10)
                ]

            # Save matrix items to database
            created_items = []
            for item in matrix_items:
                matrix_data = {
                    'project_id': project_id,
                    'title': item.get('title', 'Untitled'),
                    'pillar': item.get('pillar', 'General'),
                    'description': item.get('description', ''),
                    'priority': item.get('priority', 'medium'),
                    'status': 'not_started'
                }

                item_id = await self.db_service.create_content_matrix_item(matrix_data)
                if item_id:
                    created_items.append(item_id)

            logger.info(
                "Content matrix generated successfully",
                project_id=project_id,
                items_created=len(created_items)
            )

            return {
                'project_id': project_id,
                'items_created': len(created_items),
                'matrix_items': matrix_items[:5],  # Return first 5 for preview
                'status': 'matrix_generated'
            }

        except Exception as e:
            logger.error("Failed to generate content matrix", error=str(e))
            raise

    async def _handle_generate_title(self, job_data: Dict[str, Any]) -> Dict[str, Any]:
        """Handle title generation job"""
        try:
            topic = job_data.get('topic')
            pillar = job_data.get('pillar')
            project_id = job_data.get('project_id')

            if not topic:
                raise ValueError("Missing required field: topic")

            # Get project context if available
            project_context = ""
            if project_id:
                project = await self.db_service.get_project(project_id)
                if project:
                    project_context = f"Project: {project.get('name', '')}\nTarget Audience: {project.get('target_audience', '')}"

            # Generate titles using DeepSeek
            title_prompt = f"""Generate 5 compelling, SEO-optimized article titles for the topic: "{topic}"

{project_context}
Content Pillar: {pillar or 'General'}

Requirements:
1. Titles should be engaging and click-worthy
2. Optimized for search engines and AI discovery
3. Between 40-60 characters for optimal SEO
4. Include relevant keywords naturally
5. Appeal to the target audience

Format your response as a JSON array of strings:
["Title 1", "Title 2", "Title 3", "Title 4", "Title 5"]"""

            system_prompt = "You are an expert SEO copywriter specializing in creating compelling, search-optimized titles for AI-discoverable content."

            response = await deepseek_client.generate_content(system_prompt, title_prompt)

            # Parse the JSON response
            try:
                titles = json.loads(response)
            except json.JSONDecodeError:
                # Fallback if JSON parsing fails
                titles = [f"Optimized Title for {topic} - {i+1}" for i in range(5)]

            logger.info(
                "Titles generated successfully",
                topic=topic,
                titles_count=len(titles)
            )

            return {
                'topic': topic,
                'pillar': pillar,
                'titles': titles,
                'status': 'titles_generated'
            }

        except Exception as e:
            logger.error("Failed to generate titles", error=str(e))
            raise

    async def process_sqs_record(self, record: Dict[str, Any]):
        """Process a single SQS record from Lambda event"""
        # This method is used when running as AWS Lambda
        return await self.process_message(record)
