"""
End-to-End tests for complete Imprintly platform workflows
Tests the entire user journey from registration to content generation
"""

import pytest
import asyncio
import httpx
import json
import time
from typing import Dict, Any
import os
import sys

# Add project paths
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '../../backend'))

@pytest.mark.e2e
class TestCompleteUserWorkflow:
    """Test complete user workflow from registration to content generation"""
    
    @pytest.fixture(autouse=True)
    async def setup(self):
        """Setup for E2E tests"""
        self.base_url = os.getenv("E2E_BASE_URL", "http://localhost:8000")
        self.api_url = f"{self.base_url}/api/v1"
        self.timeout = 60.0  # Longer timeout for E2E tests
        
        # Test data
        self.test_user = {
            "email": f"e2e_test_{int(time.time())}@imprintly.pro",
            "password": "e2e_test_password_123",
            "full_name": "E2E Test User"
        }
        
        self.test_project = {
            "name": f"E2E Test Project {int(time.time())}",
            "description": "End-to-end test project for Imprintly platform",
            "content_pillars": ["AI Technology", "Content Strategy", "Digital Marketing"],
            "target_audience": "Content creators and marketing professionals",
            "brand_voice": "Professional, informative, and engaging"
        }
        
        # Initialize HTTP client
        self.client = httpx.AsyncClient(timeout=self.timeout)
        
        # Storage for created resources (for cleanup)
        self.created_resources = {
            "user_id": None,
            "project_id": None,
            "article_ids": [],
            "job_ids": []
        }
        
        yield
        
        # Cleanup
        await self.cleanup_resources()
        await self.client.aclose()
    
    async def cleanup_resources(self):
        """Clean up created test resources"""
        try:
            if hasattr(self, 'auth_headers'):
                # Delete articles
                for article_id in self.created_resources["article_ids"]:
                    try:
                        await self.client.delete(
                            f"{self.api_url}/articles/{article_id}",
                            headers=self.auth_headers
                        )
                    except Exception:
                        pass  # Ignore cleanup errors
                
                # Delete project
                if self.created_resources["project_id"]:
                    try:
                        await self.client.delete(
                            f"{self.api_url}/projects/{self.created_resources['project_id']}",
                            headers=self.auth_headers
                        )
                    except Exception:
                        pass  # Ignore cleanup errors
        except Exception:
            pass  # Ignore cleanup errors
    
    @pytest.mark.asyncio
    async def test_complete_content_creation_workflow(self):
        """Test the complete workflow from user registration to content generation"""
        
        # Step 1: User Registration
        print("🔐 Step 1: User Registration")
        registration_response = await self.client.post(
            f"{self.api_url}/auth/register",
            json=self.test_user
        )
        
        if registration_response.status_code == 409:
            # User already exists, try login
            login_response = await self.client.post(
                f"{self.api_url}/auth/login",
                json={
                    "email": self.test_user["email"],
                    "password": self.test_user["password"]
                }
            )
            assert login_response.status_code == 200
            auth_data = login_response.json()
        else:
            assert registration_response.status_code == 201
            auth_data = registration_response.json()
        
        assert "access_token" in auth_data
        assert "user" in auth_data
        
        # Store authentication data
        self.auth_token = auth_data["access_token"]
        self.auth_headers = {"Authorization": f"Bearer {self.auth_token}"}
        self.created_resources["user_id"] = auth_data["user"]["id"]
        
        print("✅ User registration/login successful")
        
        # Step 2: Create Project
        print("📁 Step 2: Project Creation")
        project_response = await self.client.post(
            f"{self.api_url}/projects/",
            json=self.test_project,
            headers=self.auth_headers
        )
        assert project_response.status_code == 201
        
        project_data = project_response.json()
        assert project_data["name"] == self.test_project["name"]
        assert "id" in project_data
        
        project_id = project_data["id"]
        self.created_resources["project_id"] = project_id
        
        print(f"✅ Project created with ID: {project_id}")
        
        # Step 3: Generate Content Matrix
        print("📋 Step 3: Content Matrix Generation")
        matrix_job_data = {
            "job_type": "generate_matrix",
            "project_id": project_id
        }
        
        matrix_job_response = await self.client.post(
            f"{self.api_url}/ai-jobs/",
            json=matrix_job_data,
            headers=self.auth_headers
        )
        assert matrix_job_response.status_code == 201
        
        matrix_job = matrix_job_response.json()
        matrix_job_id = matrix_job["id"]
        self.created_resources["job_ids"].append(matrix_job_id)
        
        # Wait for matrix generation to complete (with timeout)
        matrix_completed = await self.wait_for_job_completion(matrix_job_id, timeout=30)
        assert matrix_completed, "Content matrix generation timed out"
        
        print("✅ Content matrix generated successfully")
        
        # Step 4: Retrieve Content Matrix
        print("📊 Step 4: Retrieve Content Matrix")
        matrix_response = await self.client.get(
            f"{self.api_url}/projects/{project_id}/content-matrix",
            headers=self.auth_headers
        )
        assert matrix_response.status_code == 200
        
        content_matrix = matrix_response.json()
        assert isinstance(content_matrix, list)
        assert len(content_matrix) > 0
        
        print(f"✅ Retrieved content matrix with {len(content_matrix)} items")
        
        # Step 5: Create Article from Matrix
        print("📝 Step 5: Article Creation")
        first_matrix_item = content_matrix[0]
        article_data = {
            "title": first_matrix_item["title"],
            "project_id": project_id,
            "status": "draft",
            "pillar": first_matrix_item.get("pillar", "General")
        }
        
        article_response = await self.client.post(
            f"{self.api_url}/articles/",
            json=article_data,
            headers=self.auth_headers
        )
        assert article_response.status_code == 201
        
        article = article_response.json()
        article_id = article["id"]
        self.created_resources["article_ids"].append(article_id)
        
        print(f"✅ Article created with ID: {article_id}")
        
        # Step 6: Generate Article Draft
        print("🤖 Step 6: Article Draft Generation")
        draft_job_data = {
            "job_type": "generate_draft",
            "article_id": article_id,
            "project_id": project_id
        }
        
        draft_job_response = await self.client.post(
            f"{self.api_url}/ai-jobs/",
            json=draft_job_data,
            headers=self.auth_headers
        )
        assert draft_job_response.status_code == 201
        
        draft_job = draft_job_response.json()
        draft_job_id = draft_job["id"]
        self.created_resources["job_ids"].append(draft_job_id)
        
        # Wait for draft generation to complete
        draft_completed = await self.wait_for_job_completion(draft_job_id, timeout=45)
        assert draft_completed, "Article draft generation timed out"
        
        print("✅ Article draft generated successfully")
        
        # Step 7: Retrieve Generated Article
        print("📖 Step 7: Retrieve Generated Article")
        updated_article_response = await self.client.get(
            f"{self.api_url}/articles/{article_id}",
            headers=self.auth_headers
        )
        assert updated_article_response.status_code == 200
        
        updated_article = updated_article_response.json()
        assert updated_article["content"] is not None
        assert len(updated_article["content"]) > 100  # Should have substantial content
        assert updated_article["word_count"] > 0
        
        print(f"✅ Article retrieved with {updated_article['word_count']} words")
        
        # Step 8: Revise Article
        print("✏️ Step 8: Article Revision")
        revision_job_data = {
            "job_type": "revise_article",
            "article_id": article_id,
            "revision_feedback": "Please add more specific examples and make the content more engaging for content creators."
        }
        
        revision_job_response = await self.client.post(
            f"{self.api_url}/ai-jobs/",
            json=revision_job_data,
            headers=self.auth_headers
        )
        assert revision_job_response.status_code == 201
        
        revision_job = revision_job_response.json()
        revision_job_id = revision_job["id"]
        self.created_resources["job_ids"].append(revision_job_id)
        
        # Wait for revision to complete
        revision_completed = await self.wait_for_job_completion(revision_job_id, timeout=45)
        assert revision_completed, "Article revision timed out"
        
        print("✅ Article revision completed successfully")
        
        # Step 9: Verify Revision
        print("🔍 Step 9: Verify Article Revision")
        final_article_response = await self.client.get(
            f"{self.api_url}/articles/{article_id}",
            headers=self.auth_headers
        )
        assert final_article_response.status_code == 200
        
        final_article = final_article_response.json()
        assert final_article["content"] != updated_article["content"]  # Content should be different
        assert final_article["status"] == "revised"
        
        print("✅ Article revision verified")
        
        # Step 10: Generate Additional Titles
        print("🏷️ Step 10: Generate Additional Titles")
        title_job_data = {
            "job_type": "generate_title",
            "topic": "Advanced Content Strategy Techniques",
            "pillar": "Content Strategy",
            "project_id": project_id
        }
        
        title_job_response = await self.client.post(
            f"{self.api_url}/ai-jobs/",
            json=title_job_data,
            headers=self.auth_headers
        )
        assert title_job_response.status_code == 201
        
        title_job = title_job_response.json()
        title_job_id = title_job["id"]
        self.created_resources["job_ids"].append(title_job_id)
        
        # Wait for title generation to complete
        title_completed = await self.wait_for_job_completion(title_job_id, timeout=30)
        assert title_completed, "Title generation timed out"
        
        print("✅ Title generation completed successfully")
        
        print("\n🎉 Complete workflow test passed!")
        print("=" * 60)
        print("✅ User registration/login")
        print("✅ Project creation")
        print("✅ Content matrix generation")
        print("✅ Article creation")
        print("✅ Article draft generation")
        print("✅ Article revision")
        print("✅ Title generation")
        print("=" * 60)
    
    async def wait_for_job_completion(self, job_id: str, timeout: int = 60) -> bool:
        """Wait for a job to complete with timeout"""
        start_time = time.time()
        
        while time.time() - start_time < timeout:
            try:
                job_response = await self.client.get(
                    f"{self.api_url}/ai-jobs/{job_id}",
                    headers=self.auth_headers
                )
                
                if job_response.status_code == 200:
                    job_data = job_response.json()
                    status = job_data.get("status", "pending")
                    
                    if status == "completed":
                        return True
                    elif status == "failed":
                        print(f"❌ Job {job_id} failed: {job_data.get('error_message', 'Unknown error')}")
                        return False
                
                # Wait before checking again
                await asyncio.sleep(2)
                
            except Exception as e:
                print(f"⚠️ Error checking job status: {e}")
                await asyncio.sleep(2)
        
        print(f"⏰ Job {job_id} timed out after {timeout} seconds")
        return False

@pytest.mark.e2e
class TestErrorHandlingWorkflow:
    """Test error handling in E2E scenarios"""
    
    @pytest.fixture(autouse=True)
    async def setup(self):
        """Setup for error handling tests"""
        self.base_url = os.getenv("E2E_BASE_URL", "http://localhost:8000")
        self.api_url = f"{self.base_url}/api/v1"
        self.client = httpx.AsyncClient(timeout=30.0)
        
        yield
        
        await self.client.aclose()
    
    @pytest.mark.asyncio
    async def test_invalid_authentication_workflow(self):
        """Test workflow with invalid authentication"""
        # Try to access protected endpoint without auth
        response = await self.client.get(f"{self.api_url}/projects/")
        assert response.status_code == 401
        
        # Try with invalid token
        invalid_headers = {"Authorization": "Bearer invalid_token"}
        response = await self.client.get(f"{self.api_url}/projects/", headers=invalid_headers)
        assert response.status_code == 401
    
    @pytest.mark.asyncio
    async def test_resource_not_found_workflow(self):
        """Test workflow with non-existent resources"""
        # Try to access non-existent project
        response = await self.client.get(f"{self.api_url}/projects/nonexistent-id")
        assert response.status_code == 404
        
        # Try to access non-existent article
        response = await self.client.get(f"{self.api_url}/articles/nonexistent-id")
        assert response.status_code == 404
