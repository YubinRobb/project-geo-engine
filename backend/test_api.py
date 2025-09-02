"""
Test script for the GEO-Engine backend API
"""

import asyncio
import sys
from pathlib import Path

# Add src to path
sys.path.insert(0, str(Path(__file__).parent / "src"))

async def test_imports():
    """Test that all imports work correctly"""
    print("🔍 Testing imports...")
    
    try:
        # Test core imports
        from src.core.config import settings
        print("  ✅ Core config imported")
        
        from src.core.exceptions import GeoEngineException
        print("  ✅ Exceptions imported")
        
        # Test model imports
        from src.models import Project, Article, AIJob
        print("  ✅ Models imported")
        
        # Test schema imports
        from src.schemas import ProjectCreate, ArticleResponse
        print("  ✅ Schemas imported")
        
        # Test database
        from src.database import get_db, check_connection
        print("  ✅ Database module imported")
        
        # Test API imports
        from src.api.v1 import projects, articles, auth
        print("  ✅ API modules imported")
        
        print("✅ All imports successful!")
        return True
        
    except Exception as e:
        print(f"❌ Import error: {e}")
        return False


async def test_configuration():
    """Test configuration loading"""
    print("\n🔍 Testing configuration...")
    
    try:
        from src.core.config import settings
        
        print(f"  App name: {settings.app_name}")
        print(f"  Version: {settings.version}")
        print(f"  Debug mode: {settings.debug}")
        print(f"  API prefix: {settings.api_v1_prefix}")
        
        # Check if DeepSeek is configured
        if hasattr(settings, 'deepseek_api_key') and settings.deepseek_api_key:
            print("  ✅ DeepSeek API key configured")
        else:
            print("  ⚠️  DeepSeek API key not configured")
        
        print("✅ Configuration loaded successfully!")
        return True
        
    except Exception as e:
        print(f"❌ Configuration error: {e}")
        return False


async def test_database_connection():
    """Test database connection"""
    print("\n🔍 Testing database connection...")
    
    try:
        from src.database import check_connection
        
        if check_connection():
            print("✅ Database connection successful!")
            return True
        else:
            print("❌ Database connection failed")
            return False
            
    except Exception as e:
        print(f"❌ Database connection error: {e}")
        return False


async def test_models():
    """Test model creation"""
    print("\n🔍 Testing model creation...")
    
    try:
        from src.models.project import Project
        from src.models.article import Article, ArticleStatus
        from src.models.ai_job import AIJob, JobType, JobStatus
        from uuid import uuid4
        
        # Test model instantiation (without saving to DB)
        project = Project(
            user_id=uuid4(),
            name="Test Project",
            content_pillars=["pillar1", "pillar2"],
            total_articles_goal=10
        )
        print("  ✅ Project model created")
        
        article = Article(
            project_id=uuid4(),
            user_id=uuid4(),
            title="Test Article",
            pillar="pillar1",
            status=ArticleStatus.NOT_STARTED.value
        )
        print("  ✅ Article model created")
        
        ai_job = AIJob(
            user_id=uuid4(),
            job_type=JobType.GENERATE_DRAFT.value,
            status=JobStatus.QUEUED.value
        )
        print("  ✅ AI Job model created")
        
        print("✅ All models created successfully!")
        return True
        
    except Exception as e:
        print(f"❌ Model creation error: {e}")
        return False


async def test_schemas():
    """Test schema validation"""
    print("\n🔍 Testing schema validation...")
    
    try:
        from src.schemas.project import ProjectCreate, ProjectResponse
        from src.schemas.article import ArticleCreate
        
        # Test valid project creation
        project_data = ProjectCreate(
            name="Test Project",
            content_pillars=["Content Marketing", "SEO"],
            total_articles_goal=25,
            target_audience="Marketing professionals",
            industry="Technology"
        )
        print("  ✅ ProjectCreate schema validated")
        
        # Test valid article creation
        article_data = ArticleCreate(
            title="How to Optimize Content for Search Engines",
            pillar="SEO",
            target_keywords=["SEO", "content optimization"],
            priority_score=8
        )
        print("  ✅ ArticleCreate schema validated")
        
        print("✅ All schemas validated successfully!")
        return True
        
    except Exception as e:
        print(f"❌ Schema validation error: {e}")
        return False


async def test_fastapi_app():
    """Test FastAPI app creation"""
    print("\n🔍 Testing FastAPI app...")
    
    try:
        from main import app
        
        print(f"  App title: {app.title}")
        print(f"  App version: {app.version}")
        print(f"  Routes count: {len(app.routes)}")
        
        # Check if main routes are registered
        route_paths = [route.path for route in app.routes if hasattr(route, 'path')]
        
        expected_routes = ["/", "/health", "/api/v1/projects", "/api/v1/articles", "/api/v1/auth"]
        
        for expected_route in expected_routes:
            if any(expected_route in path for path in route_paths):
                print(f"  ✅ Route {expected_route} registered")
            else:
                print(f"  ⚠️  Route {expected_route} not found")
        
        print("✅ FastAPI app created successfully!")
        return True
        
    except Exception as e:
        print(f"❌ FastAPI app error: {e}")
        return False


async def main():
    """Run all tests"""
    print("🚀 GEO-Engine Backend API Test Suite")
    print("=" * 50)
    
    tests = [
        ("Imports", test_imports),
        ("Configuration", test_configuration),
        ("Database Connection", test_database_connection),
        ("Models", test_models),
        ("Schemas", test_schemas),
        ("FastAPI App", test_fastapi_app),
    ]
    
    results = []
    for test_name, test_func in tests:
        try:
            result = await test_func()
            results.append((test_name, result))
        except Exception as e:
            print(f"❌ {test_name} test failed with exception: {e}")
            results.append((test_name, False))
    
    print("\n" + "=" * 50)
    print("📊 Test Results Summary:")
    
    passed = 0
    total = len(results)
    
    for test_name, result in results:
        status = "✅ PASS" if result else "❌ FAIL"
        print(f"  {status} - {test_name}")
        if result:
            passed += 1
    
    print(f"\nResults: {passed}/{total} tests passed")
    
    if passed == total:
        print("🎉 All tests passed! Backend API is ready.")
        print("\nNext steps:")
        print("1. Start the API server: uvicorn main:app --reload")
        print("2. Visit http://localhost:8000/docs for API documentation")
        print("3. Test the endpoints with real requests")
    else:
        print("❌ Some tests failed. Please check the errors above.")


if __name__ == "__main__":
    asyncio.run(main())
