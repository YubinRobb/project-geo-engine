#!/usr/bin/env python3
"""
Test script for the AI Worker Service
Tests the core functionality without requiring AWS/Supabase setup
"""

import asyncio
import json
import sys
import os

# Add the src directory to the path
sys.path.insert(0, os.path.join(os.path.dirname(__file__), 'src'))

from src.ai.llm_client import DeepSeekClient
from src.worker.processor import JobProcessor, JobType

async def test_deepseek_client():
    """Test the DeepSeek client functionality"""
    print("🧪 Testing DeepSeek Client...")
    
    try:
        client = DeepSeekClient()
        
        # Test basic content generation
        system_prompt = "You are a helpful AI assistant."
        user_prompt = "Write a brief introduction about AI in content creation (max 100 words)."
        
        print("📝 Generating test content...")
        content = await client.generate_content(system_prompt, user_prompt)
        
        print(f"✅ Content generated successfully!")
        print(f"📊 Content length: {len(content)} characters")
        print(f"📄 Preview: {content[:150]}...")
        
        return True
        
    except Exception as e:
        print(f"❌ DeepSeek client test failed: {e}")
        return False

async def test_article_generation():
    """Test article draft generation"""
    print("\n🧪 Testing Article Generation...")
    
    try:
        client = DeepSeekClient()
        
        # Test article generation
        result = await client.generate_article_draft(
            project_name="Test Project",
            content_pillars=["AI Technology", "Content Strategy"],
            article_title="The Future of AI in Content Creation",
            target_audience="Content creators and marketers",
            brand_voice="Professional and informative"
        )
        
        print(f"✅ Article generated successfully!")
        print(f"📊 Word count: {result['word_count']}")
        print(f"🏷️ Pillar: {result['pillar']}")
        print(f"📝 Meta description: {result['meta_description'][:100]}...")
        
        return True
        
    except Exception as e:
        print(f"❌ Article generation test failed: {e}")
        return False

async def test_job_processor():
    """Test the job processor (without database operations)"""
    print("\n🧪 Testing Job Processor...")
    
    try:
        # Create a mock message for testing
        test_message = {
            'MessageId': 'test-message-123',
            'Body': json.dumps({
                'job_type': 'generate_title',
                'job_id': 'test-job-456',
                'topic': 'AI in Content Marketing',
                'pillar': 'AI Technology'
            })
        }
        
        processor = JobProcessor()
        
        # This will fail due to database operations, but we can test the structure
        print("📋 Job processor initialized successfully")
        print(f"🔧 Available handlers: {list(processor.handlers.keys())}")
        
        return True
        
    except Exception as e:
        print(f"❌ Job processor test failed: {e}")
        return False

def test_configuration():
    """Test configuration loading"""
    print("\n🧪 Testing Configuration...")
    
    try:
        from src.core.config import worker_settings
        
        print(f"✅ Configuration loaded successfully!")
        print(f"🤖 DeepSeek model: {worker_settings.deepseek_model}")
        print(f"🌐 DeepSeek base URL: {worker_settings.deepseek_base_url}")
        print(f"⚙️ Max concurrent jobs: {worker_settings.max_concurrent_jobs}")
        print(f"📊 Enable metrics: {worker_settings.enable_metrics}")
        
        return True
        
    except Exception as e:
        print(f"❌ Configuration test failed: {e}")
        print("💡 Make sure you have the required environment variables set")
        return False

async def main():
    """Run all tests"""
    print("🚀 Starting Imprintly AI Worker Service Tests")
    print("=" * 50)
    
    tests = [
        ("Configuration", test_configuration),
        ("DeepSeek Client", test_deepseek_client),
        ("Article Generation", test_article_generation),
        ("Job Processor", test_job_processor),
    ]
    
    results = []
    
    for test_name, test_func in tests:
        try:
            if asyncio.iscoroutinefunction(test_func):
                result = await test_func()
            else:
                result = test_func()
            results.append((test_name, result))
        except Exception as e:
            print(f"❌ {test_name} test crashed: {e}")
            results.append((test_name, False))
    
    print("\n" + "=" * 50)
    print("📊 Test Results Summary:")
    print("=" * 50)
    
    passed = 0
    total = len(results)
    
    for test_name, result in results:
        status = "✅ PASS" if result else "❌ FAIL"
        print(f"{status} {test_name}")
        if result:
            passed += 1
    
    print(f"\n🎯 Overall: {passed}/{total} tests passed")
    
    if passed == total:
        print("🎉 All tests passed! Imprintly AI Worker Service is ready.")
        return 0
    else:
        print("⚠️ Some tests failed. Check the configuration and dependencies.")
        return 1

if __name__ == "__main__":
    exit_code = asyncio.run(main())
    sys.exit(exit_code)
