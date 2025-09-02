#!/usr/bin/env python3
"""
Comprehensive Integration Tests for Imprintly Platform
Tests the full workflow from frontend to backend to AI worker
"""

import asyncio
import pytest
import httpx
import json
import os
import sys
from typing import Dict, Any
from datetime import datetime

# Add project paths
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '../../backend'))
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '../../ai-worker/src'))

from backend.src.core.config import settings
from backend.src.database import get_supabase_client

class TestImprintlyIntegration:
    """Integration tests for the complete Imprintly platform"""
    
    @pytest.fixture(autouse=True)
    async def setup(self):
        """Setup test environment"""
        self.base_url = "http://localhost:8000"
        self.api_url = f"{self.base_url}/api/v1"
        self.test_user_email = "test@imprintly.pro"
        self.test_project_data = {
            "name": "Integration Test Project",
            "description": "Test project for integration testing",
            "content_pillars": ["AI Technology", "Content Strategy", "Marketing"],
            "target_audience": "Content creators and marketers",
            "brand_voice": "Professional and informative"
        }
        
        # Initialize HTTP client
        self.client = httpx.AsyncClient(timeout=30.0)
        
        # Test database connection
        self.supabase = get_supabase_client()
        
        yield
        
        # Cleanup
        await self.client.aclose()
    
    async def test_backend_health_check(self):
        """Test that backend is running and healthy"""
        try:
            response = await self.client.get(f"{self.base_url}/health")
            assert response.status_code == 200
            
            health_data = response.json()
            assert health_data["status"] == "healthy"
            assert "timestamp" in health_data
            
            print("✅ Backend health check passed")
            
        except Exception as e:
            pytest.fail(f"Backend health check failed: {e}")
    
    async def test_database_connection(self):
        """Test database connectivity"""
        try:
            # Test basic database query
            response = self.supabase.table('projects').select('id').limit(1).execute()
            assert response.data is not None
            
            print("✅ Database connection test passed")
            
        except Exception as e:
            pytest.fail(f"Database connection test failed: {e}")
    
    async def test_user_authentication_flow(self):
        """Test complete user authentication flow"""
        try:
            # Test user registration/login
            auth_data = {
                "email": self.test_user_email,
                "password": "test_password_123"
            }
            
            # Try to register (or login if already exists)
            response = await self.client.post(f"{self.api_url}/auth/register", json=auth_data)
            
            if response.status_code == 409:  # User already exists
                # Try login instead
                response = await self.client.post(f"{self.api_url}/auth/login", json=auth_data)
            
            assert response.status_code in [200, 201]
            
            auth_response = response.json()
            assert "access_token" in auth_response
            assert "user" in auth_response
            
            # Store token for subsequent requests
            self.auth_token = auth_response["access_token"]
            self.auth_headers = {"Authorization": f"Bearer {self.auth_token}"}
            
            print("✅ User authentication flow test passed")
            
        except Exception as e:
            pytest.fail(f"User authentication test failed: {e}")
    
    async def test_project_crud_operations(self):
        """Test complete project CRUD operations"""
        try:
            # Ensure we have auth token
            if not hasattr(self, 'auth_headers'):
                await self.test_user_authentication_flow()
            
            # Create project
            response = await self.client.post(
                f"{self.api_url}/projects/",
                json=self.test_project_data,
                headers=self.auth_headers
            )
            assert response.status_code == 201
            
            project = response.json()
            assert project["name"] == self.test_project_data["name"]
            assert "id" in project
            
            project_id = project["id"]
            self.test_project_id = project_id
            
            # Read project
            response = await self.client.get(
                f"{self.api_url}/projects/{project_id}",
                headers=self.auth_headers
            )
            assert response.status_code == 200
            
            retrieved_project = response.json()
            assert retrieved_project["id"] == project_id
            
            # Update project
            update_data = {"description": "Updated description for integration test"}
            response = await self.client.patch(
                f"{self.api_url}/projects/{project_id}",
                json=update_data,
                headers=self.auth_headers
            )
            assert response.status_code == 200
            
            updated_project = response.json()
            assert updated_project["description"] == update_data["description"]
            
            print("✅ Project CRUD operations test passed")
            
        except Exception as e:
            pytest.fail(f"Project CRUD test failed: {e}")
    
    async def test_article_generation_workflow(self):
        """Test complete article generation workflow"""
        try:
            # Ensure we have a test project
            if not hasattr(self, 'test_project_id'):
                await self.test_project_crud_operations()
            
            # Create article
            article_data = {
                "title": "Test Article for Integration",
                "project_id": self.test_project_id,
                "status": "draft"
            }
            
            response = await self.client.post(
                f"{self.api_url}/articles/",
                json=article_data,
                headers=self.auth_headers
            )
            assert response.status_code == 201
            
            article = response.json()
            assert article["title"] == article_data["title"]
            assert "id" in article
            
            article_id = article["id"]
            self.test_article_id = article_id
            
            # Test article generation job creation
            job_data = {
                "job_type": "generate_draft",
                "article_id": article_id,
                "project_id": self.test_project_id
            }
            
            response = await self.client.post(
                f"{self.api_url}/ai-jobs/",
                json=job_data,
                headers=self.auth_headers
            )
            assert response.status_code == 201
            
            job = response.json()
            assert job["job_type"] == "generate_draft"
            assert "id" in job
            
            job_id = job["id"]
            
            # Check job status
            response = await self.client.get(
                f"{self.api_url}/ai-jobs/{job_id}",
                headers=self.auth_headers
            )
            assert response.status_code == 200
            
            job_status = response.json()
            assert job_status["id"] == job_id
            
            print("✅ Article generation workflow test passed")
            
        except Exception as e:
            pytest.fail(f"Article generation workflow test failed: {e}")
    
    async def test_content_matrix_generation(self):
        """Test content matrix generation"""
        try:
            # Ensure we have a test project
            if not hasattr(self, 'test_project_id'):
                await self.test_project_crud_operations()
            
            # Create content matrix generation job
            job_data = {
                "job_type": "generate_matrix",
                "project_id": self.test_project_id
            }
            
            response = await self.client.post(
                f"{self.api_url}/ai-jobs/",
                json=job_data,
                headers=self.auth_headers
            )
            assert response.status_code == 201
            
            job = response.json()
            assert job["job_type"] == "generate_matrix"
            
            # Get content matrix for project
            response = await self.client.get(
                f"{self.api_url}/projects/{self.test_project_id}/content-matrix",
                headers=self.auth_headers
            )
            assert response.status_code == 200
            
            matrix = response.json()
            assert isinstance(matrix, list)
            
            print("✅ Content matrix generation test passed")
            
        except Exception as e:
            pytest.fail(f"Content matrix generation test failed: {e}")
    
    async def test_api_error_handling(self):
        """Test API error handling"""
        try:
            # Test 404 error
            response = await self.client.get(f"{self.api_url}/projects/nonexistent-id")
            assert response.status_code == 404
            
            # Test 401 error (no auth)
            response = await self.client.get(f"{self.api_url}/projects/")
            assert response.status_code == 401
            
            # Test 400 error (invalid data)
            response = await self.client.post(
                f"{self.api_url}/projects/",
                json={"invalid": "data"},
                headers=self.auth_headers if hasattr(self, 'auth_headers') else {}
            )
            assert response.status_code in [400, 422]
            
            print("✅ API error handling test passed")
            
        except Exception as e:
            pytest.fail(f"API error handling test failed: {e}")
    
    async def test_cleanup_test_data(self):
        """Clean up test data"""
        try:
            if hasattr(self, 'auth_headers'):
                # Delete test article if exists
                if hasattr(self, 'test_article_id'):
                    await self.client.delete(
                        f"{self.api_url}/articles/{self.test_article_id}",
                        headers=self.auth_headers
                    )
                
                # Delete test project if exists
                if hasattr(self, 'test_project_id'):
                    await self.client.delete(
                        f"{self.api_url}/projects/{self.test_project_id}",
                        headers=self.auth_headers
                    )
            
            print("✅ Test data cleanup completed")
            
        except Exception as e:
            print(f"⚠️ Test cleanup warning: {e}")

# Test runner
async def run_integration_tests():
    """Run all integration tests"""
    print("🚀 Starting Imprintly Platform Integration Tests")
    print("=" * 60)
    
    test_instance = TestImprintlyIntegration()
    await test_instance.setup()
    
    tests = [
        ("Backend Health Check", test_instance.test_backend_health_check),
        ("Database Connection", test_instance.test_database_connection),
        ("User Authentication", test_instance.test_user_authentication_flow),
        ("Project CRUD Operations", test_instance.test_project_crud_operations),
        ("Article Generation Workflow", test_instance.test_article_generation_workflow),
        ("Content Matrix Generation", test_instance.test_content_matrix_generation),
        ("API Error Handling", test_instance.test_api_error_handling),
        ("Cleanup Test Data", test_instance.test_cleanup_test_data),
    ]
    
    passed = 0
    total = len(tests)
    
    for test_name, test_func in tests:
        try:
            print(f"\n🧪 Running: {test_name}")
            await test_func()
            passed += 1
        except Exception as e:
            print(f"❌ {test_name} failed: {e}")
    
    print("\n" + "=" * 60)
    print(f"📊 Integration Test Results: {passed}/{total} tests passed")
    
    if passed == total:
        print("🎉 All integration tests passed!")
        return 0
    else:
        print("⚠️ Some integration tests failed.")
        return 1

if __name__ == "__main__":
    exit_code = asyncio.run(run_integration_tests())
    sys.exit(exit_code)
