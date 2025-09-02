"""
Unit tests for Imprintly backend API endpoints
"""

import pytest
import asyncio
from unittest.mock import Mock, AsyncMock, patch
from fastapi.testclient import TestClient
from fastapi import status
import json

# Import the FastAPI app
import sys
import os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '../../../backend'))

from main import app
from src.core.exceptions import ImprintlyException, ProjectNotFoundError, ArticleNotFoundError

class TestProjectEndpoints:
    """Test project-related API endpoints"""
    
    @pytest.fixture
    def client(self):
        """Create test client"""
        return TestClient(app)
    
    @pytest.fixture
    def mock_auth_user(self):
        """Mock authenticated user"""
        return {
            "id": "test-user-123",
            "email": "test@imprintly.pro",
            "full_name": "Test User"
        }
    
    @pytest.fixture
    def sample_project_data(self):
        """Sample project data for testing"""
        return {
            "name": "Test Project",
            "description": "A test project",
            "content_pillars": ["AI", "Technology"],
            "target_audience": "Developers",
            "brand_voice": "Technical"
        }
    
    @patch('src.api.v1.projects.get_current_user')
    @patch('src.api.v1.projects.get_supabase_client')
    def test_create_project_success(self, mock_supabase, mock_get_user, client, mock_auth_user, sample_project_data):
        """Test successful project creation"""
        # Mock user authentication
        mock_get_user.return_value = mock_auth_user
        
        # Mock database response
        mock_table = Mock()
        mock_supabase.return_value.table.return_value = mock_table
        mock_table.insert.return_value = mock_table
        mock_table.execute.return_value = Mock(data=[{
            "id": "project-123",
            **sample_project_data,
            "user_id": mock_auth_user["id"]
        }])
        
        # Make request
        response = client.post(
            "/api/v1/projects/",
            json=sample_project_data,
            headers={"Authorization": "Bearer test-token"}
        )
        
        # Assertions
        assert response.status_code == status.HTTP_201_CREATED
        data = response.json()
        assert data["name"] == sample_project_data["name"]
        assert "id" in data
    
    @patch('src.api.v1.projects.get_current_user')
    def test_create_project_unauthorized(self, mock_get_user, client, sample_project_data):
        """Test project creation without authentication"""
        mock_get_user.side_effect = ImprintlyException("Unauthorized", 401)
        
        response = client.post("/api/v1/projects/", json=sample_project_data)
        
        assert response.status_code == status.HTTP_401_UNAUTHORIZED
    
    @patch('src.api.v1.projects.get_current_user')
    @patch('src.api.v1.projects.get_supabase_client')
    def test_get_project_success(self, mock_supabase, mock_get_user, client, mock_auth_user):
        """Test successful project retrieval"""
        mock_get_user.return_value = mock_auth_user
        
        project_data = {
            "id": "project-123",
            "name": "Test Project",
            "user_id": mock_auth_user["id"]
        }
        
        mock_table = Mock()
        mock_supabase.return_value.table.return_value = mock_table
        mock_table.select.return_value = mock_table
        mock_table.eq.return_value = mock_table
        mock_table.execute.return_value = Mock(data=[project_data])
        
        response = client.get(
            "/api/v1/projects/project-123",
            headers={"Authorization": "Bearer test-token"}
        )
        
        assert response.status_code == status.HTTP_200_OK
        data = response.json()
        assert data["id"] == "project-123"
    
    @patch('src.api.v1.projects.get_current_user')
    @patch('src.api.v1.projects.get_supabase_client')
    def test_get_project_not_found(self, mock_supabase, mock_get_user, client, mock_auth_user):
        """Test project not found"""
        mock_get_user.return_value = mock_auth_user
        
        mock_table = Mock()
        mock_supabase.return_value.table.return_value = mock_table
        mock_table.select.return_value = mock_table
        mock_table.eq.return_value = mock_table
        mock_table.execute.return_value = Mock(data=[])
        
        response = client.get(
            "/api/v1/projects/nonexistent",
            headers={"Authorization": "Bearer test-token"}
        )
        
        assert response.status_code == status.HTTP_404_NOT_FOUND

class TestArticleEndpoints:
    """Test article-related API endpoints"""
    
    @pytest.fixture
    def client(self):
        """Create test client"""
        return TestClient(app)
    
    @pytest.fixture
    def sample_article_data(self):
        """Sample article data for testing"""
        return {
            "title": "Test Article",
            "project_id": "project-123",
            "status": "draft"
        }
    
    @patch('src.api.v1.articles.get_current_user')
    @patch('src.api.v1.articles.get_supabase_client')
    def test_create_article_success(self, mock_supabase, mock_get_user, client, sample_article_data):
        """Test successful article creation"""
        mock_user = {"id": "user-123", "email": "test@imprintly.pro"}
        mock_get_user.return_value = mock_user
        
        mock_table = Mock()
        mock_supabase.return_value.table.return_value = mock_table
        mock_table.insert.return_value = mock_table
        mock_table.execute.return_value = Mock(data=[{
            "id": "article-123",
            **sample_article_data,
            "user_id": mock_user["id"]
        }])
        
        response = client.post(
            "/api/v1/articles/",
            json=sample_article_data,
            headers={"Authorization": "Bearer test-token"}
        )
        
        assert response.status_code == status.HTTP_201_CREATED
        data = response.json()
        assert data["title"] == sample_article_data["title"]
    
    @patch('src.api.v1.articles.get_current_user')
    @patch('src.api.v1.articles.get_supabase_client')
    def test_update_article_success(self, mock_supabase, mock_get_user, client):
        """Test successful article update"""
        mock_user = {"id": "user-123", "email": "test@imprintly.pro"}
        mock_get_user.return_value = mock_user
        
        update_data = {"title": "Updated Article Title"}
        
        mock_table = Mock()
        mock_supabase.return_value.table.return_value = mock_table
        mock_table.update.return_value = mock_table
        mock_table.eq.return_value = mock_table
        mock_table.execute.return_value = Mock(data=[{
            "id": "article-123",
            "title": "Updated Article Title",
            "user_id": mock_user["id"]
        }])
        
        response = client.patch(
            "/api/v1/articles/article-123",
            json=update_data,
            headers={"Authorization": "Bearer test-token"}
        )
        
        assert response.status_code == status.HTTP_200_OK
        data = response.json()
        assert data["title"] == update_data["title"]

class TestAIJobEndpoints:
    """Test AI job-related API endpoints"""
    
    @pytest.fixture
    def client(self):
        """Create test client"""
        return TestClient(app)
    
    @pytest.fixture
    def sample_job_data(self):
        """Sample AI job data for testing"""
        return {
            "job_type": "generate_draft",
            "article_id": "article-123",
            "project_id": "project-123"
        }
    
    @patch('src.api.v1.ai_jobs.get_current_user')
    @patch('src.api.v1.ai_jobs.get_supabase_client')
    @patch('src.api.v1.ai_jobs.send_job_to_queue')
    def test_create_ai_job_success(self, mock_send_job, mock_supabase, mock_get_user, client, sample_job_data):
        """Test successful AI job creation"""
        mock_user = {"id": "user-123", "email": "test@imprintly.pro"}
        mock_get_user.return_value = mock_user
        
        # Mock database response
        mock_table = Mock()
        mock_supabase.return_value.table.return_value = mock_table
        mock_table.insert.return_value = mock_table
        mock_table.execute.return_value = Mock(data=[{
            "id": "job-123",
            **sample_job_data,
            "status": "pending",
            "user_id": mock_user["id"]
        }])
        
        # Mock queue service
        mock_send_job.return_value = "message-123"
        
        response = client.post(
            "/api/v1/ai-jobs/",
            json=sample_job_data,
            headers={"Authorization": "Bearer test-token"}
        )
        
        assert response.status_code == status.HTTP_201_CREATED
        data = response.json()
        assert data["job_type"] == sample_job_data["job_type"]
        assert data["status"] == "pending"
    
    @patch('src.api.v1.ai_jobs.get_current_user')
    @patch('src.api.v1.ai_jobs.get_supabase_client')
    def test_get_ai_job_status(self, mock_supabase, mock_get_user, client):
        """Test AI job status retrieval"""
        mock_user = {"id": "user-123", "email": "test@imprintly.pro"}
        mock_get_user.return_value = mock_user
        
        job_data = {
            "id": "job-123",
            "job_type": "generate_draft",
            "status": "completed",
            "user_id": mock_user["id"]
        }
        
        mock_table = Mock()
        mock_supabase.return_value.table.return_value = mock_table
        mock_table.select.return_value = mock_table
        mock_table.eq.return_value = mock_table
        mock_table.execute.return_value = Mock(data=[job_data])
        
        response = client.get(
            "/api/v1/ai-jobs/job-123",
            headers={"Authorization": "Bearer test-token"}
        )
        
        assert response.status_code == status.HTTP_200_OK
        data = response.json()
        assert data["id"] == "job-123"
        assert data["status"] == "completed"

class TestAuthEndpoints:
    """Test authentication-related API endpoints"""
    
    @pytest.fixture
    def client(self):
        """Create test client"""
        return TestClient(app)
    
    @pytest.fixture
    def sample_user_data(self):
        """Sample user data for testing"""
        return {
            "email": "test@imprintly.pro",
            "password": "test_password_123",
            "full_name": "Test User"
        }
    
    @patch('src.api.v1.auth.get_supabase_client')
    def test_register_user_success(self, mock_supabase, client, sample_user_data):
        """Test successful user registration"""
        mock_auth = Mock()
        mock_supabase.return_value.auth = mock_auth
        mock_auth.sign_up.return_value = Mock(
            user=Mock(id="user-123", email=sample_user_data["email"]),
            session=Mock(access_token="test-token")
        )
        
        response = client.post("/api/v1/auth/register", json=sample_user_data)
        
        assert response.status_code == status.HTTP_201_CREATED
        data = response.json()
        assert "access_token" in data
        assert "user" in data
    
    @patch('src.api.v1.auth.get_supabase_client')
    def test_login_user_success(self, mock_supabase, client):
        """Test successful user login"""
        login_data = {
            "email": "test@imprintly.pro",
            "password": "test_password_123"
        }
        
        mock_auth = Mock()
        mock_supabase.return_value.auth = mock_auth
        mock_auth.sign_in_with_password.return_value = Mock(
            user=Mock(id="user-123", email=login_data["email"]),
            session=Mock(access_token="test-token")
        )
        
        response = client.post("/api/v1/auth/login", json=login_data)
        
        assert response.status_code == status.HTTP_200_OK
        data = response.json()
        assert "access_token" in data
        assert "user" in data
    
    def test_login_invalid_credentials(self, client):
        """Test login with invalid credentials"""
        login_data = {
            "email": "invalid@example.com",
            "password": "wrong_password"
        }
        
        with patch('src.api.v1.auth.get_supabase_client') as mock_supabase:
            mock_auth = Mock()
            mock_supabase.return_value.auth = mock_auth
            mock_auth.sign_in_with_password.side_effect = Exception("Invalid credentials")
            
            response = client.post("/api/v1/auth/login", json=login_data)
            
            assert response.status_code == status.HTTP_401_UNAUTHORIZED
