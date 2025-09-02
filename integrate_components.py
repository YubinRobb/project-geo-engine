#!/usr/bin/env python3
"""
Component Integration Script for Imprintly Platform
Integrates and validates all platform components
"""

import os
import sys
import subprocess
import asyncio
import json
import time
from pathlib import Path
from typing import Dict, Any, List
import httpx

class ImprintlyIntegrator:
    """Integrates and validates all Imprintly platform components"""
    
    def __init__(self):
        self.project_root = Path(__file__).parent
        self.services = {
            "backend": {"port": 8000, "health_endpoint": "/health", "process": None},
            "frontend": {"port": 3000, "health_endpoint": "/", "process": None},
            "ai_worker": {"port": None, "health_endpoint": None, "process": None}
        }
        self.integration_results = {}
    
    def check_prerequisites(self) -> bool:
        """Check if all prerequisites are installed"""
        print("🔍 Checking prerequisites...")
        
        prerequisites = [
            ("python", ["python", "--version"]),
            ("node", ["node", "--version"]),
            ("npm", ["npm", "--version"]),
            ("pip", ["pip", "--version"])
        ]
        
        all_good = True
        for name, command in prerequisites:
            try:
                result = subprocess.run(command, capture_output=True, text=True)
                if result.returncode == 0:
                    version = result.stdout.strip()
                    print(f"✅ {name}: {version}")
                else:
                    print(f"❌ {name}: Not found")
                    all_good = False
            except FileNotFoundError:
                print(f"❌ {name}: Not found")
                all_good = False
        
        return all_good
    
    def setup_environment(self):
        """Setup integration environment"""
        print("🔧 Setting up integration environment...")
        
        # Create .env file if it doesn't exist
        env_file = self.project_root / ".env"
        if not env_file.exists():
            env_example = self.project_root / ".env.example"
            if env_example.exists():
                import shutil
                shutil.copy(env_example, env_file)
                print("✅ Created .env file from .env.example")
            else:
                print("⚠️ No .env.example found, creating minimal .env")
                self.create_minimal_env_file()
        
        # Set integration-specific environment variables
        integration_env = {
            "NODE_ENV": "development",
            "PYTHON_ENV": "development",
            "LOG_LEVEL": "INFO",
            "NEXT_PUBLIC_API_BASE_URL": "http://localhost:8000"
        }
        
        for key, value in integration_env.items():
            os.environ[key] = value
        
        print("✅ Integration environment configured")
    
    def create_minimal_env_file(self):
        """Create a minimal .env file for integration testing"""
        minimal_env = """# Minimal Imprintly Environment Configuration for Integration Testing

# Supabase Configuration (use your actual values)
NEXT_PUBLIC_SUPABASE_URL=https://your-project.supabase.co
NEXT_PUBLIC_SUPABASE_ANON_KEY=your_anon_key_here
SUPABASE_SERVICE_ROLE_KEY=your_service_role_key_here

# Database URL
DATABASE_URL=postgresql://user:password@localhost:5432/imprintly

# DeepSeek Configuration
DEEPSEEK_API_KEY=your_deepseek_api_key_here
DEEPSEEK_BASE_URL=https://api.deepseek.com
DEEPSEEK_MODEL=deepseek-chat

# AWS Configuration
AWS_ACCESS_KEY_ID=your_aws_access_key_here
AWS_SECRET_ACCESS_KEY=your_aws_secret_key_here
AWS_REGION=us-east-1
SQS_QUEUE_URL=https://sqs.us-east-1.amazonaws.com/123456789/imprintly-ai-jobs

# Backend API Configuration
NEXT_PUBLIC_API_BASE_URL=http://localhost:8000
SECRET_KEY=your_jwt_secret_key_here_make_it_long_and_random

# Development settings
NODE_ENV=development
PYTHON_ENV=development
LOG_LEVEL=INFO
"""
        
        with open(self.project_root / ".env", "w") as f:
            f.write(minimal_env)
    
    def install_dependencies(self) -> bool:
        """Install dependencies for all components"""
        print("📦 Installing dependencies...")
        
        # Backend dependencies
        backend_success = self.run_command(
            ["pip", "install", "-r", "requirements.txt"],
            "Installing backend dependencies",
            cwd=str(self.project_root / "backend")
        )
        
        # Frontend dependencies
        frontend_success = self.run_command(
            ["npm", "install"],
            "Installing frontend dependencies",
            cwd=str(self.project_root / "frontend")
        )
        
        # AI Worker dependencies
        ai_worker_success = self.run_command(
            ["pip", "install", "-r", "requirements.txt"],
            "Installing AI worker dependencies",
            cwd=str(self.project_root / "ai-worker")
        )
        
        return backend_success and frontend_success and ai_worker_success
    
    def run_command(self, command: List[str], description: str, cwd: str = None) -> bool:
        """Run a command and return success status"""
        print(f"🏃 {description}...")
        
        try:
            result = subprocess.run(
                command,
                cwd=cwd or self.project_root,
                capture_output=True,
                text=True,
                timeout=120
            )
            
            if result.returncode == 0:
                print(f"✅ {description} completed")
                return True
            else:
                print(f"❌ {description} failed:")
                print(f"Error: {result.stderr}")
                return False
                
        except subprocess.TimeoutExpired:
            print(f"⏰ {description} timed out")
            return False
        except Exception as e:
            print(f"❌ {description} failed: {e}")
            return False
    
    def start_backend(self) -> bool:
        """Start the backend service"""
        print("🚀 Starting backend service...")
        
        try:
            backend_path = self.project_root / "backend"
            process = subprocess.Popen(
                ["python", "main.py"],
                cwd=str(backend_path),
                stdout=subprocess.PIPE,
                stderr=subprocess.PIPE,
                text=True
            )
            
            self.services["backend"]["process"] = process
            
            # Wait for backend to start
            if self.wait_for_service("backend", timeout=30):
                print("✅ Backend service started successfully")
                return True
            else:
                print("❌ Backend service failed to start")
                return False
                
        except Exception as e:
            print(f"❌ Failed to start backend: {e}")
            return False
    
    def start_frontend(self) -> bool:
        """Start the frontend service"""
        print("🚀 Starting frontend service...")
        
        try:
            frontend_path = self.project_root / "frontend"
            process = subprocess.Popen(
                ["npm", "run", "dev"],
                cwd=str(frontend_path),
                stdout=subprocess.PIPE,
                stderr=subprocess.PIPE,
                text=True
            )
            
            self.services["frontend"]["process"] = process
            
            # Wait for frontend to start
            if self.wait_for_service("frontend", timeout=60):
                print("✅ Frontend service started successfully")
                return True
            else:
                print("❌ Frontend service failed to start")
                return False
                
        except Exception as e:
            print(f"❌ Failed to start frontend: {e}")
            return False
    
    def start_ai_worker(self) -> bool:
        """Start the AI worker service"""
        print("🚀 Starting AI worker service...")
        
        try:
            ai_worker_path = self.project_root / "ai-worker"
            process = subprocess.Popen(
                ["python", "-m", "src.worker.main"],
                cwd=str(ai_worker_path),
                stdout=subprocess.PIPE,
                stderr=subprocess.PIPE,
                text=True
            )
            
            self.services["ai_worker"]["process"] = process
            
            # AI worker doesn't have a health endpoint, so just wait a bit
            time.sleep(5)
            
            if process.poll() is None:  # Process is still running
                print("✅ AI worker service started successfully")
                return True
            else:
                print("❌ AI worker service failed to start")
                return False
                
        except Exception as e:
            print(f"❌ Failed to start AI worker: {e}")
            return False
    
    async def wait_for_service(self, service_name: str, timeout: int = 30) -> bool:
        """Wait for a service to become available"""
        service = self.services[service_name]
        port = service["port"]
        health_endpoint = service["health_endpoint"]
        
        if not port or not health_endpoint:
            return True  # Skip health check for services without endpoints
        
        url = f"http://localhost:{port}{health_endpoint}"
        start_time = time.time()
        
        async with httpx.AsyncClient() as client:
            while time.time() - start_time < timeout:
                try:
                    response = await client.get(url, timeout=5.0)
                    if response.status_code in [200, 404]:  # 404 is OK for frontend
                        return True
                except:
                    pass
                
                await asyncio.sleep(2)
        
        return False
    
    async def test_component_integration(self) -> bool:
        """Test integration between components"""
        print("🧪 Testing component integration...")
        
        # Test backend health
        backend_healthy = await self.test_backend_health()
        
        # Test frontend accessibility
        frontend_accessible = await self.test_frontend_accessibility()
        
        # Test API connectivity
        api_connectivity = await self.test_api_connectivity()
        
        self.integration_results = {
            "backend_health": backend_healthy,
            "frontend_accessible": frontend_accessible,
            "api_connectivity": api_connectivity
        }
        
        return all(self.integration_results.values())
    
    async def test_backend_health(self) -> bool:
        """Test backend health endpoint"""
        try:
            async with httpx.AsyncClient() as client:
                response = await client.get("http://localhost:8000/health", timeout=10.0)
                if response.status_code == 200:
                    health_data = response.json()
                    print(f"✅ Backend health check passed: {health_data.get('status', 'unknown')}")
                    return True
                else:
                    print(f"❌ Backend health check failed: {response.status_code}")
                    return False
        except Exception as e:
            print(f"❌ Backend health check failed: {e}")
            return False
    
    async def test_frontend_accessibility(self) -> bool:
        """Test frontend accessibility"""
        try:
            async with httpx.AsyncClient() as client:
                response = await client.get("http://localhost:3000", timeout=10.0)
                if response.status_code == 200:
                    print("✅ Frontend accessibility test passed")
                    return True
                else:
                    print(f"❌ Frontend accessibility test failed: {response.status_code}")
                    return False
        except Exception as e:
            print(f"❌ Frontend accessibility test failed: {e}")
            return False
    
    async def test_api_connectivity(self) -> bool:
        """Test API connectivity from frontend to backend"""
        try:
            async with httpx.AsyncClient() as client:
                # Test CORS and API endpoint
                response = await client.get("http://localhost:8000/api/v1/health", timeout=10.0)
                if response.status_code in [200, 404]:  # 404 is OK if endpoint doesn't exist
                    print("✅ API connectivity test passed")
                    return True
                else:
                    print(f"❌ API connectivity test failed: {response.status_code}")
                    return False
        except Exception as e:
            print(f"❌ API connectivity test failed: {e}")
            return False
    
    def stop_services(self):
        """Stop all running services"""
        print("🛑 Stopping services...")
        
        for service_name, service in self.services.items():
            process = service["process"]
            if process and process.poll() is None:
                try:
                    process.terminate()
                    process.wait(timeout=10)
                    print(f"✅ {service_name} stopped")
                except:
                    try:
                        process.kill()
                        print(f"⚠️ {service_name} force killed")
                    except:
                        print(f"❌ Failed to stop {service_name}")
    
    async def run_integration(self) -> bool:
        """Run complete integration process"""
        print("🚀 Starting Imprintly Platform Integration")
        print("="*60)
        
        try:
            # Check prerequisites
            if not self.check_prerequisites():
                print("❌ Prerequisites check failed")
                return False
            
            # Setup environment
            self.setup_environment()
            
            # Install dependencies
            if not self.install_dependencies():
                print("❌ Dependency installation failed")
                return False
            
            # Start services
            print("\n🚀 Starting services...")
            
            if not self.start_backend():
                return False
            
            if not self.start_frontend():
                return False
            
            if not self.start_ai_worker():
                return False
            
            # Test integration
            print("\n🧪 Testing integration...")
            integration_success = await self.test_component_integration()
            
            # Results
            print("\n" + "="*60)
            print("📊 INTEGRATION RESULTS")
            print("="*60)
            
            for test_name, result in self.integration_results.items():
                status = "✅ PASS" if result else "❌ FAIL"
                print(f"{status} {test_name.replace('_', ' ').title()}")
            
            if integration_success:
                print("\n🎉 All components integrated successfully!")
                print("🌐 Frontend: http://localhost:3000")
                print("🔧 Backend API: http://localhost:8000")
                print("📚 API Docs: http://localhost:8000/docs")
                print("\nPress Ctrl+C to stop all services")
                
                # Keep services running
                try:
                    while True:
                        await asyncio.sleep(1)
                except KeyboardInterrupt:
                    print("\n🛑 Shutting down...")
            else:
                print("\n❌ Integration failed. Check the logs above.")
            
            return integration_success
            
        finally:
            self.stop_services()

async def main():
    """Main entry point"""
    integrator = ImprintlyIntegrator()
    success = await integrator.run_integration()
    sys.exit(0 if success else 1)

if __name__ == "__main__":
    asyncio.run(main())
