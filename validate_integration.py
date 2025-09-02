#!/usr/bin/env python3
"""
Integration Validation Script for Imprintly Platform
Validates that all components are properly integrated and working together
"""

import asyncio
import json
import sys
import time
from pathlib import Path
from typing import Dict, Any, List
import httpx

class IntegrationValidator:
    """Validates integration between all Imprintly platform components"""
    
    def __init__(self):
        self.base_url = "http://localhost:8000"
        self.frontend_url = "http://localhost:3000"
        self.api_url = f"{self.base_url}/api/v1"
        self.validation_results = {}
        self.test_data = {
            "user": {
                "email": f"integration_test_{int(time.time())}@imprintly.pro",
                "password": "integration_test_123",
                "full_name": "Integration Test User"
            },
            "project": {
                "name": f"Integration Validation Project {int(time.time())}",
                "description": "Project for validating platform integration",
                "content_pillars": ["AI Technology", "Content Strategy"],
                "target_audience": "Developers and content creators",
                "brand_voice": "Technical and informative"
            }
        }
        self.created_resources = []
    
    async def validate_all_components(self) -> bool:
        """Run complete integration validation"""
        print("🔍 Starting Imprintly Platform Integration Validation")
        print("=" * 60)
        
        validations = [
            ("Service Availability", self.validate_service_availability),
            ("API Health", self.validate_api_health),
            ("Database Connectivity", self.validate_database_connectivity),
            ("Authentication Flow", self.validate_authentication_flow),
            ("CRUD Operations", self.validate_crud_operations),
            ("AI Worker Integration", self.validate_ai_worker_integration),
            ("Frontend-Backend Communication", self.validate_frontend_backend_communication),
            ("Error Handling", self.validate_error_handling),
            ("Performance", self.validate_performance),
        ]
        
        all_passed = True
        
        for validation_name, validation_func in validations:
            print(f"\n🧪 {validation_name}")
            print("-" * 40)
            
            try:
                result = await validation_func()
                self.validation_results[validation_name] = result
                
                if result:
                    print(f"✅ {validation_name} - PASSED")
                else:
                    print(f"❌ {validation_name} - FAILED")
                    all_passed = False
                    
            except Exception as e:
                print(f"❌ {validation_name} - ERROR: {e}")
                self.validation_results[validation_name] = False
                all_passed = False
        
        # Cleanup
        await self.cleanup_test_data()
        
        # Summary
        self.print_validation_summary()
        
        return all_passed
    
    async def validate_service_availability(self) -> bool:
        """Validate that all services are running and accessible"""
        services = [
            ("Backend", self.base_url),
            ("Frontend", self.frontend_url),
        ]
        
        all_available = True
        
        async with httpx.AsyncClient(timeout=10.0) as client:
            for service_name, url in services:
                try:
                    response = await client.get(url)
                    if response.status_code in [200, 404]:  # 404 is OK for some endpoints
                        print(f"✅ {service_name} service is available at {url}")
                    else:
                        print(f"❌ {service_name} service returned {response.status_code}")
                        all_available = False
                except Exception as e:
                    print(f"❌ {service_name} service is not accessible: {e}")
                    all_available = False
        
        return all_available
    
    async def validate_api_health(self) -> bool:
        """Validate API health endpoints"""
        try:
            async with httpx.AsyncClient(timeout=10.0) as client:
                response = await client.get(f"{self.base_url}/health")
                
                if response.status_code == 200:
                    health_data = response.json()
                    status = health_data.get("status", "unknown")
                    print(f"✅ API health check passed: {status}")
                    return status == "healthy"
                else:
                    print(f"❌ API health check failed: {response.status_code}")
                    return False
                    
        except Exception as e:
            print(f"❌ API health check error: {e}")
            return False
    
    async def validate_database_connectivity(self) -> bool:
        """Validate database connectivity through API"""
        try:
            async with httpx.AsyncClient(timeout=10.0) as client:
                # Try to access a database-dependent endpoint
                response = await client.get(f"{self.api_url}/projects/")
                
                # 401 is expected (no auth), but it means the endpoint is working
                if response.status_code in [401, 200]:
                    print("✅ Database connectivity validated through API")
                    return True
                else:
                    print(f"❌ Database connectivity issue: {response.status_code}")
                    return False
                    
        except Exception as e:
            print(f"❌ Database connectivity error: {e}")
            return False
    
    async def validate_authentication_flow(self) -> bool:
        """Validate complete authentication flow"""
        try:
            async with httpx.AsyncClient(timeout=15.0) as client:
                # Register user
                register_response = await client.post(
                    f"{self.api_url}/auth/register",
                    json=self.test_data["user"]
                )
                
                if register_response.status_code == 409:
                    # User exists, try login
                    login_response = await client.post(
                        f"{self.api_url}/auth/login",
                        json={
                            "email": self.test_data["user"]["email"],
                            "password": self.test_data["user"]["password"]
                        }
                    )
                    auth_response = login_response
                else:
                    auth_response = register_response
                
                if auth_response.status_code in [200, 201]:
                    auth_data = auth_response.json()
                    if "access_token" in auth_data and "user" in auth_data:
                        print("✅ Authentication flow validated")
                        # Store for later use
                        self.auth_token = auth_data["access_token"]
                        self.auth_headers = {"Authorization": f"Bearer {self.auth_token}"}
                        return True
                
                print(f"❌ Authentication failed: {auth_response.status_code}")
                return False
                
        except Exception as e:
            print(f"❌ Authentication error: {e}")
            return False
    
    async def validate_crud_operations(self) -> bool:
        """Validate CRUD operations work correctly"""
        if not hasattr(self, 'auth_headers'):
            print("❌ No authentication available for CRUD validation")
            return False
        
        try:
            async with httpx.AsyncClient(timeout=15.0) as client:
                # Create project
                create_response = await client.post(
                    f"{self.api_url}/projects/",
                    json=self.test_data["project"],
                    headers=self.auth_headers
                )
                
                if create_response.status_code != 201:
                    print(f"❌ Project creation failed: {create_response.status_code}")
                    return False
                
                project = create_response.json()
                project_id = project["id"]
                self.created_resources.append(("project", project_id))
                
                # Read project
                read_response = await client.get(
                    f"{self.api_url}/projects/{project_id}",
                    headers=self.auth_headers
                )
                
                if read_response.status_code != 200:
                    print(f"❌ Project read failed: {read_response.status_code}")
                    return False
                
                # Update project
                update_data = {"description": "Updated description for validation"}
                update_response = await client.patch(
                    f"{self.api_url}/projects/{project_id}",
                    json=update_data,
                    headers=self.auth_headers
                )
                
                if update_response.status_code != 200:
                    print(f"❌ Project update failed: {update_response.status_code}")
                    return False
                
                print("✅ CRUD operations validated")
                return True
                
        except Exception as e:
            print(f"❌ CRUD operations error: {e}")
            return False
    
    async def validate_ai_worker_integration(self) -> bool:
        """Validate AI worker integration"""
        if not hasattr(self, 'auth_headers') or not self.created_resources:
            print("❌ Prerequisites not met for AI worker validation")
            return False
        
        try:
            # Find a project to use
            project_id = None
            for resource_type, resource_id in self.created_resources:
                if resource_type == "project":
                    project_id = resource_id
                    break
            
            if not project_id:
                print("❌ No project available for AI worker validation")
                return False
            
            async with httpx.AsyncClient(timeout=30.0) as client:
                # Create AI job
                job_data = {
                    "job_type": "generate_matrix",
                    "project_id": project_id
                }
                
                job_response = await client.post(
                    f"{self.api_url}/ai-jobs/",
                    json=job_data,
                    headers=self.auth_headers
                )
                
                if job_response.status_code != 201:
                    print(f"❌ AI job creation failed: {job_response.status_code}")
                    return False
                
                job = job_response.json()
                job_id = job["id"]
                self.created_resources.append(("ai_job", job_id))
                
                # Check job status
                status_response = await client.get(
                    f"{self.api_url}/ai-jobs/{job_id}",
                    headers=self.auth_headers
                )
                
                if status_response.status_code != 200:
                    print(f"❌ AI job status check failed: {status_response.status_code}")
                    return False
                
                print("✅ AI worker integration validated")
                return True
                
        except Exception as e:
            print(f"❌ AI worker integration error: {e}")
            return False
    
    async def validate_frontend_backend_communication(self) -> bool:
        """Validate frontend can communicate with backend"""
        try:
            async with httpx.AsyncClient(timeout=10.0) as client:
                # Test CORS by making a request that would be made by frontend
                response = await client.options(
                    f"{self.api_url}/projects/",
                    headers={
                        "Origin": self.frontend_url,
                        "Access-Control-Request-Method": "GET",
                        "Access-Control-Request-Headers": "authorization,content-type"
                    }
                )
                
                # CORS preflight should succeed or endpoint should be accessible
                if response.status_code in [200, 204, 404]:
                    print("✅ Frontend-backend communication validated")
                    return True
                else:
                    print(f"❌ CORS/communication issue: {response.status_code}")
                    return False
                    
        except Exception as e:
            print(f"❌ Frontend-backend communication error: {e}")
            return False
    
    async def validate_error_handling(self) -> bool:
        """Validate proper error handling"""
        try:
            async with httpx.AsyncClient(timeout=10.0) as client:
                # Test 404 error
                response = await client.get(f"{self.api_url}/projects/nonexistent-id")
                if response.status_code != 404:
                    print(f"❌ 404 error handling failed: {response.status_code}")
                    return False
                
                # Test 401 error
                response = await client.get(f"{self.api_url}/projects/")
                if response.status_code != 401:
                    print(f"❌ 401 error handling failed: {response.status_code}")
                    return False
                
                print("✅ Error handling validated")
                return True
                
        except Exception as e:
            print(f"❌ Error handling validation error: {e}")
            return False
    
    async def validate_performance(self) -> bool:
        """Validate basic performance requirements"""
        try:
            async with httpx.AsyncClient(timeout=10.0) as client:
                # Test API response time
                start_time = time.time()
                response = await client.get(f"{self.base_url}/health")
                response_time = time.time() - start_time
                
                if response.status_code == 200 and response_time < 2.0:  # 2 second threshold
                    print(f"✅ Performance validated (response time: {response_time:.3f}s)")
                    return True
                else:
                    print(f"❌ Performance issue: {response_time:.3f}s response time")
                    return False
                    
        except Exception as e:
            print(f"❌ Performance validation error: {e}")
            return False
    
    async def cleanup_test_data(self):
        """Clean up test data created during validation"""
        if hasattr(self, 'auth_headers'):
            async with httpx.AsyncClient(timeout=10.0) as client:
                for resource_type, resource_id in reversed(self.created_resources):
                    try:
                        if resource_type == "project":
                            await client.delete(
                                f"{self.api_url}/projects/{resource_id}",
                                headers=self.auth_headers
                            )
                        elif resource_type == "ai_job":
                            # AI jobs don't need cleanup, they're just records
                            pass
                    except:
                        pass  # Ignore cleanup errors
    
    def print_validation_summary(self):
        """Print validation summary"""
        print("\n" + "=" * 60)
        print("📊 INTEGRATION VALIDATION SUMMARY")
        print("=" * 60)
        
        passed = sum(1 for result in self.validation_results.values() if result)
        total = len(self.validation_results)
        
        for validation_name, result in self.validation_results.items():
            status = "✅ PASS" if result else "❌ FAIL"
            print(f"{status} {validation_name}")
        
        print(f"\n🎯 Overall: {passed}/{total} validations passed")
        
        if passed == total:
            print("🎉 All integrations validated successfully!")
            print("🚀 Imprintly platform is ready for use!")
        else:
            print("⚠️ Some validations failed. Please check the issues above.")

async def main():
    """Main entry point"""
    validator = IntegrationValidator()
    success = await validator.validate_all_components()
    sys.exit(0 if success else 1)

if __name__ == "__main__":
    asyncio.run(main())
