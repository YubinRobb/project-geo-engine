"""
Unit tests for Imprintly AI Worker Job Processor
"""

import pytest
import asyncio
import json
from unittest.mock import Mock, AsyncMock, patch
import sys
import os

# Add AI worker path
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '../../../ai-worker/src'))

from worker.processor import JobProcessor, JobType
from services.database import DatabaseService
from ai.llm_client import DeepSeekClient

class TestJobProcessor:
    """Test the AI Worker Job Processor"""
    
    @pytest.fixture
    def mock_database_service(self):
        """Mock database service"""
        mock_db = AsyncMock(spec=DatabaseService)
        
        # Mock database responses
        mock_db.get_article.return_value = {
            "id": "article-123",
            "title": "Test Article",
            "project_id": "project-123",
            "content": "Existing content"
        }
        
        mock_db.get_project.return_value = {
            "id": "project-123",
            "name": "Test Project",
            "content_pillars": ["AI Technology", "Content Strategy"],
            "target_audience": "Developers",
            "brand_voice": "Technical"
        }
        
        mock_db.update_article.return_value = True
        mock_db.update_ai_job.return_value = True
        mock_db.create_content_matrix_item.return_value = "matrix-item-123"
        
        return mock_db
    
    @pytest.fixture
    def mock_deepseek_client(self):
        """Mock DeepSeek client"""
        mock_client = AsyncMock(spec=DeepSeekClient)
        
        # Mock article generation
        mock_client.generate_article_draft.return_value = {
            "title": "Generated Article",
            "content": "# Generated Article\n\nThis is AI-generated content.",
            "meta_description": "AI-generated article description",
            "word_count": 250,
            "pillar": "AI Technology",
            "generated_with": "deepseek-chat"
        }
        
        # Mock content revision
        mock_client.revise_article.return_value = "# Revised Article\n\nThis is revised content."
        
        # Mock general content generation
        mock_client.generate_content.return_value = json.dumps([
            {
                "title": "Article 1",
                "pillar": "AI Technology",
                "description": "Description 1",
                "priority": "high"
            },
            {
                "title": "Article 2",
                "pillar": "Content Strategy",
                "description": "Description 2",
                "priority": "medium"
            }
        ])
        
        return mock_client
    
    @pytest.fixture
    def job_processor(self, mock_database_service, mock_deepseek_client):
        """Create job processor with mocked dependencies"""
        with patch('worker.processor.DatabaseService', return_value=mock_database_service), \
             patch('worker.processor.deepseek_client', mock_deepseek_client):
            processor = JobProcessor()
            processor.db_service = mock_database_service
            return processor
    
    @pytest.mark.asyncio
    async def test_process_generate_draft_job(self, job_processor, mock_database_service, mock_deepseek_client):
        """Test article draft generation job processing"""
        # Prepare test message
        message = {
            'MessageId': 'test-message-123',
            'Body': json.dumps({
                'job_type': 'generate_draft',
                'job_id': 'job-123',
                'article_id': 'article-123',
                'project_id': 'project-123'
            })
        }
        
        # Process the message
        result = await job_processor.process_message(message)
        
        # Assertions
        assert result['job_type'] == 'generate_draft'
        assert result['job_id'] == 'job-123'
        assert result['status'] == 'completed'
        assert 'result' in result
        
        # Verify database calls
        mock_database_service.get_article.assert_called_once_with('article-123')
        mock_database_service.get_project.assert_called_once_with('project-123')
        mock_database_service.update_ai_job.assert_called()
        mock_database_service.update_article.assert_called()
        
        # Verify AI client call
        mock_deepseek_client.generate_article_draft.assert_called_once()
    
    @pytest.mark.asyncio
    async def test_process_revise_article_job(self, job_processor, mock_database_service, mock_deepseek_client):
        """Test article revision job processing"""
        # Prepare test message
        message = {
            'MessageId': 'test-message-456',
            'Body': json.dumps({
                'job_type': 'revise_article',
                'job_id': 'job-456',
                'article_id': 'article-123',
                'revision_feedback': 'Please add more examples and improve clarity'
            })
        }
        
        # Process the message
        result = await job_processor.process_message(message)
        
        # Assertions
        assert result['job_type'] == 'revise_article'
        assert result['job_id'] == 'job-456'
        assert result['status'] == 'completed'
        
        # Verify AI client call
        mock_deepseek_client.revise_article.assert_called_once()
        
        # Verify database update
        mock_database_service.update_article.assert_called()
    
    @pytest.mark.asyncio
    async def test_process_generate_matrix_job(self, job_processor, mock_database_service, mock_deepseek_client):
        """Test content matrix generation job processing"""
        # Prepare test message
        message = {
            'MessageId': 'test-message-789',
            'Body': json.dumps({
                'job_type': 'generate_matrix',
                'job_id': 'job-789',
                'project_id': 'project-123'
            })
        }
        
        # Process the message
        result = await job_processor.process_message(message)
        
        # Assertions
        assert result['job_type'] == 'generate_matrix'
        assert result['job_id'] == 'job-789'
        assert result['status'] == 'completed'
        assert 'result' in result
        assert result['result']['items_created'] == 2
        
        # Verify database calls
        mock_database_service.get_project.assert_called_once_with('project-123')
        mock_database_service.create_content_matrix_item.assert_called()
        
        # Verify AI client call
        mock_deepseek_client.generate_content.assert_called_once()
    
    @pytest.mark.asyncio
    async def test_process_generate_title_job(self, job_processor, mock_database_service, mock_deepseek_client):
        """Test title generation job processing"""
        # Mock title generation response
        mock_deepseek_client = job_processor.handlers[JobType.GENERATE_TITLE].__self__
        mock_deepseek_client.generate_content.return_value = json.dumps([
            "AI-Powered Content Strategy Guide",
            "The Future of Content Marketing with AI",
            "Building Effective Content Strategies",
            "Content Creation in the AI Era",
            "Strategic Content Planning for 2024"
        ])
        
        # Prepare test message
        message = {
            'MessageId': 'test-message-101',
            'Body': json.dumps({
                'job_type': 'generate_title',
                'job_id': 'job-101',
                'topic': 'AI Content Strategy',
                'pillar': 'AI Technology',
                'project_id': 'project-123'
            })
        }
        
        # Process the message
        result = await job_processor.process_message(message)
        
        # Assertions
        assert result['job_type'] == 'generate_title'
        assert result['job_id'] == 'job-101'
        assert result['status'] == 'completed'
        assert 'result' in result
        assert len(result['result']['titles']) == 5
    
    @pytest.mark.asyncio
    async def test_process_invalid_job_type(self, job_processor):
        """Test processing invalid job type"""
        # Prepare test message with invalid job type
        message = {
            'MessageId': 'test-message-invalid',
            'Body': json.dumps({
                'job_type': 'invalid_job_type',
                'job_id': 'job-invalid'
            })
        }
        
        # Process the message and expect exception
        with pytest.raises(ValueError, match="Unsupported job type"):
            await job_processor.process_message(message)
    
    @pytest.mark.asyncio
    async def test_process_message_with_database_error(self, job_processor, mock_database_service):
        """Test handling database errors during job processing"""
        # Mock database error
        mock_database_service.get_article.side_effect = Exception("Database connection failed")
        
        # Prepare test message
        message = {
            'MessageId': 'test-message-error',
            'Body': json.dumps({
                'job_type': 'generate_draft',
                'job_id': 'job-error',
                'article_id': 'article-123',
                'project_id': 'project-123'
            })
        }
        
        # Process the message and expect exception
        with pytest.raises(Exception, match="Database connection failed"):
            await job_processor.process_message(message)
        
        # Verify error handling - job status should be updated to failed
        mock_database_service.update_ai_job.assert_called()
    
    @pytest.mark.asyncio
    async def test_process_message_with_ai_error(self, job_processor, mock_deepseek_client):
        """Test handling AI service errors during job processing"""
        # Mock AI service error
        mock_deepseek_client.generate_article_draft.side_effect = Exception("AI service unavailable")
        
        # Prepare test message
        message = {
            'MessageId': 'test-message-ai-error',
            'Body': json.dumps({
                'job_type': 'generate_draft',
                'job_id': 'job-ai-error',
                'article_id': 'article-123',
                'project_id': 'project-123'
            })
        }
        
        # Process the message and expect exception
        with pytest.raises(Exception, match="AI service unavailable"):
            await job_processor.process_message(message)
    
    @pytest.mark.asyncio
    async def test_process_malformed_message(self, job_processor):
        """Test processing malformed message"""
        # Prepare malformed message
        message = {
            'MessageId': 'test-message-malformed',
            'Body': 'invalid json content'
        }
        
        # Process the message and expect exception
        with pytest.raises(json.JSONDecodeError):
            await job_processor.process_message(message)
    
    def test_job_processor_initialization(self):
        """Test job processor initialization"""
        with patch('worker.processor.DatabaseService'), \
             patch('worker.processor.deepseek_client'):
            processor = JobProcessor()
            
            # Verify handlers are properly initialized
            assert JobType.GENERATE_DRAFT in processor.handlers
            assert JobType.REVISE_ARTICLE in processor.handlers
            assert JobType.GENERATE_MATRIX in processor.handlers
            assert JobType.GENERATE_TITLE in processor.handlers
            
            # Verify all handlers are callable
            for job_type, handler in processor.handlers.items():
                assert callable(handler)

class TestJobProcessorHelpers:
    """Test helper methods and utilities"""
    
    def test_job_type_enum(self):
        """Test JobType enum values"""
        assert JobType.GENERATE_DRAFT.value == "generate_draft"
        assert JobType.REVISE_ARTICLE.value == "revise_article"
        assert JobType.GENERATE_MATRIX.value == "generate_matrix"
        assert JobType.GENERATE_TITLE.value == "generate_title"
    
    def test_job_type_validation(self):
        """Test job type validation"""
        # Valid job types
        valid_types = ["generate_draft", "revise_article", "generate_matrix", "generate_title"]
        for job_type in valid_types:
            assert JobType(job_type) is not None
        
        # Invalid job type
        with pytest.raises(ValueError):
            JobType("invalid_job_type")
