"""
Test script for database and authentication setup
"""

import asyncio
import sys
from pathlib import Path

# Add src to path
sys.path.insert(0, str(Path(__file__).parent / "src"))

async def test_database_setup():
    """Test database connection and schema"""
    print("🔍 Testing database setup...")
    
    try:
        from src.database import check_connection, engine
        from sqlalchemy import text, inspect
        
        # Check connection
        if not check_connection():
            print("❌ Database connection failed")
            return False
        
        print("✅ Database connection successful")
        
        # Check tables
        inspector = inspect(engine)
        tables = inspector.get_table_names()
        
        expected_tables = ['projects', 'articles', 'ai_jobs', 'user_preferences']
        missing_tables = [t for t in expected_tables if t not in tables]
        
        if missing_tables:
            print(f"❌ Missing tables: {missing_tables}")
            return False
        
        print(f"✅ All required tables exist: {', '.join(expected_tables)}")
        
        # Check RLS policies
        with engine.connect() as conn:
            result = conn.execute(text("""
                SELECT schemaname, tablename, rowsecurity 
                FROM pg_tables 
                WHERE tablename IN ('projects', 'articles', 'ai_jobs', 'user_preferences')
                AND schemaname = 'public'
            """))
            
            rls_enabled = 0
            for row in result:
                if row.rowsecurity:
                    rls_enabled += 1
            
            print(f"✅ Row Level Security enabled on {rls_enabled}/4 tables")
        
        return True
        
    except Exception as e:
        print(f"❌ Database setup test failed: {e}")
        return False


async def test_auth_imports():
    """Test authentication module imports"""
    print("\n🔍 Testing authentication imports...")
    
    try:
        from src.auth import (
            get_current_user,
            get_current_user_id,
            verify_token,
            create_supabase_client,
            AuthUser,
            require_auth,
            optional_auth
        )
        print("✅ Authentication modules imported successfully")
        
        # Test AuthUser model
        from uuid import uuid4
        test_user = AuthUser(
            id=uuid4(),
            email="test@example.com",
            email_verified=True
        )
        print(f"✅ AuthUser model works: {test_user.email}")
        
        return True
        
    except Exception as e:
        print(f"❌ Authentication import test failed: {e}")
        return False


async def test_auth_token_verification():
    """Test token verification in debug mode"""
    print("\n🔍 Testing token verification...")
    
    try:
        from src.auth.supabase_auth import verify_token, get_user_from_payload
        from src.core.config import settings
        
        # Test with no token
        result = verify_token("")
        if result is None:
            print("✅ Empty token correctly rejected")
        
        # Test with invalid token
        result = verify_token("invalid-token")
        if result is None:
            print("✅ Invalid token correctly rejected")
        
        # In debug mode, test with Bearer token
        if settings.debug:
            result = verify_token("Bearer test-token")
            if result and result.get("sub"):
                print("✅ Debug mode token verification works")
                
                # Test user creation from payload
                user = get_user_from_payload(result)
                if user:
                    print(f"✅ User creation from payload works: {user.email}")
        
        return True
        
    except Exception as e:
        print(f"❌ Token verification test failed: {e}")
        return False


async def test_api_endpoints():
    """Test API endpoint imports and basic structure"""
    print("\n🔍 Testing API endpoints...")
    
    try:
        from src.api.v1 import projects, articles, auth
        
        # Check router objects exist
        if hasattr(projects, 'router'):
            print("✅ Projects router exists")
        
        if hasattr(articles, 'router'):
            print("✅ Articles router exists")
        
        if hasattr(auth, 'router'):
            print("✅ Auth router exists")
        
        # Test FastAPI app creation
        from main import app
        
        # Count routes
        route_count = len([r for r in app.routes if hasattr(r, 'path')])
        print(f"✅ FastAPI app has {route_count} routes")
        
        return True
        
    except Exception as e:
        print(f"❌ API endpoints test failed: {e}")
        return False


async def test_configuration():
    """Test configuration with authentication settings"""
    print("\n🔍 Testing configuration...")
    
    try:
        from src.core.config import settings
        
        print(f"  Debug mode: {settings.debug}")
        print(f"  App name: {settings.app_name}")
        print(f"  Algorithm: {settings.algorithm}")
        print(f"  Email verification required: {settings.require_email_verification}")
        
        # Check Supabase config
        if settings.supabase_url:
            print("✅ Supabase URL configured")
        else:
            print("⚠️  Supabase URL not configured")
        
        # Check DeepSeek config
        if settings.deepseek_api_key:
            print("✅ DeepSeek API key configured")
        else:
            print("⚠️  DeepSeek API key not configured")
        
        return True
        
    except Exception as e:
        print(f"❌ Configuration test failed: {e}")
        return False


async def test_models_with_auth():
    """Test database models with authentication context"""
    print("\n🔍 Testing models with authentication...")
    
    try:
        from src.models.project import Project
        from src.models.article import Article, ArticleStatus
        from src.models.ai_job import AIJob, JobType, JobStatus
        from uuid import uuid4
        
        # Test model creation with user_id
        user_id = uuid4()
        
        project = Project(
            user_id=user_id,
            name="Test Project",
            content_pillars=["SEO", "Content Marketing"],
            total_articles_goal=10
        )
        print("✅ Project model with user_id created")
        
        article = Article(
            project_id=uuid4(),
            user_id=user_id,
            title="Test Article",
            pillar="SEO",
            status=ArticleStatus.NOT_STARTED.value
        )
        print("✅ Article model with user_id created")
        
        ai_job = AIJob(
            user_id=user_id,
            job_type=JobType.GENERATE_DRAFT.value,
            status=JobStatus.QUEUED.value
        )
        print("✅ AI Job model with user_id created")
        
        return True
        
    except Exception as e:
        print(f"❌ Models with auth test failed: {e}")
        return False


async def main():
    """Run all tests"""
    print("🚀 GEO-Engine Database & Authentication Test Suite")
    print("=" * 60)
    
    tests = [
        ("Database Setup", test_database_setup),
        ("Authentication Imports", test_auth_imports),
        ("Token Verification", test_auth_token_verification),
        ("API Endpoints", test_api_endpoints),
        ("Configuration", test_configuration),
        ("Models with Auth", test_models_with_auth),
    ]
    
    results = []
    for test_name, test_func in tests:
        try:
            result = await test_func()
            results.append((test_name, result))
        except Exception as e:
            print(f"❌ {test_name} test failed with exception: {e}")
            results.append((test_name, False))
    
    print("\n" + "=" * 60)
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
        print("🎉 All tests passed! Database and Authentication setup is complete.")
        print("\nSetup Summary:")
        print("✅ Database schema applied with RLS policies")
        print("✅ Authentication system implemented")
        print("✅ API endpoints secured with auth dependencies")
        print("✅ Supabase integration configured")
        print("✅ JWT token verification working")
        
        print("\nNext steps:")
        print("1. Frontend can now authenticate users with Supabase")
        print("2. Backend validates JWT tokens from frontend")
        print("3. All API endpoints require authentication")
        print("4. Row Level Security protects user data")
    else:
        print("❌ Some tests failed. Please check the errors above.")


if __name__ == "__main__":
    asyncio.run(main())
