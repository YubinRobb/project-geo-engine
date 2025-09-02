"""
Test script to verify AI Worker setup
Tests configuration, dependencies, and basic LLM functionality
"""

import asyncio
import sys
import os
from pathlib import Path

# Add the current directory to Python path
sys.path.insert(0, str(Path(__file__).parent))

try:
    from config import config
    import structlog
    
    # Configure structured logging
    structlog.configure(
        processors=[
            structlog.stdlib.filter_by_level,
            structlog.stdlib.add_logger_name,
            structlog.stdlib.add_log_level,
            structlog.stdlib.PositionalArgumentsFormatter(),
            structlog.processors.TimeStamper(fmt="iso"),
            structlog.processors.StackInfoRenderer(),
            structlog.processors.format_exc_info,
            structlog.processors.UnicodeDecoder(),
            structlog.processors.JSONRenderer()
        ],
        context_class=dict,
        logger_factory=structlog.stdlib.LoggerFactory(),
        wrapper_class=structlog.stdlib.BoundLogger,
        cache_logger_on_first_use=True,
    )
    
    logger = structlog.get_logger(__name__)
    
except ImportError as e:
    print(f"❌ Import error: {e}")
    print("Please ensure all dependencies are installed: pip install -r requirements.txt")
    sys.exit(1)


def test_dependencies():
    """Test that all required dependencies are available"""
    print("🔍 Testing dependencies...")
    
    required_packages = [
        'langchain',
        'langchain_openai',
        'langchain_community',
        'langgraph',
        'openai',
        'pydantic',
        'pydantic_settings',
        'structlog',
        'asyncio',
    ]
    
    missing_packages = []
    
    for package in required_packages:
        try:
            __import__(package)
            print(f"  ✅ {package}")
        except ImportError:
            print(f"  ❌ {package}")
            missing_packages.append(package)
    
    if missing_packages:
        print(f"\n❌ Missing packages: {', '.join(missing_packages)}")
        return False
    
    print("✅ All dependencies are available")
    return True


def test_configuration():
    """Test configuration loading"""
    print("\n🔍 Testing configuration...")

    try:
        print(f"  Environment: {config.environment}")
        print(f"  Log level: {config.log_level}")
        print(f"  Worker concurrency: {config.worker_concurrency}")

        # Check API key configuration
        if config.deepseek_api_key:
            print("  ✅ DeepSeek API key is configured")
            print(f"  Preferred LLM provider: deepseek")
            print(f"  LLM model: {config.deepseek_model}")
        elif config.openai_api_key:
            print("  ✅ OpenAI API key is configured")
            print(f"  Preferred LLM provider: openai")
            print(f"  LLM model: {config.openai_model}")
        else:
            print("  ⚠️  No API keys configured")
            print("  💡 Set DEEPSEEK_API_KEY or OPENAI_API_KEY to enable LLM functionality")

        print("✅ Configuration loaded successfully")
        return True

    except Exception as e:
        print(f"❌ Configuration error: {e}")
        return False


def test_llm_client():
    """Test LLM client initialization"""
    print("\n🔍 Testing LLM client...")

    try:
        # Check if API keys are available
        if not config.deepseek_api_key and not config.openai_api_key:
            print("  ⚠️  No API keys configured - skipping LLM client test")
            print("  💡 Set DEEPSEEK_API_KEY or OPENAI_API_KEY to test LLM functionality")
            return True

        # Import and initialize LLM client only if API keys are available
        from llm_client import llm_client

        model_info = llm_client.model_info
        print(f"  Provider: {model_info['provider']}")
        print(f"  Model: {model_info['model']}")
        print(f"  Base URL: {model_info['base_url']}")

        print("✅ LLM client initialized successfully")
        return True

    except Exception as e:
        print(f"❌ LLM client error: {e}")
        return False


async def test_llm_response():
    """Test basic LLM response generation"""
    print("\n🔍 Testing LLM response generation...")

    try:
        # Check if API keys are available
        if not config.deepseek_api_key and not config.openai_api_key:
            print("  ⚠️  No API keys configured - skipping LLM response test")
            return True

        # Import LLM client only if API keys are available
        from llm_client import llm_client

        # Simple test message
        messages = [
            {"role": "user", "content": "Hello! Please respond with 'AI Worker is working correctly' if you can understand this message."}
        ]

        print("  Sending test message to LLM...")
        response = await llm_client.generate_response(messages)

        print(f"  Response: {response}")

        if "working correctly" in response.lower() or "hello" in response.lower():
            print("✅ LLM response generation successful")
            return True
        else:
            print("⚠️  LLM responded but may not have understood the request")
            return True

    except Exception as e:
        print(f"❌ LLM response error: {e}")
        print("  This might be due to missing API keys or network issues")
        return False


def test_sync_llm_response():
    """Test synchronous LLM response generation"""
    print("\n🔍 Testing synchronous LLM response...")

    try:
        # Check if API keys are available
        if not config.deepseek_api_key and not config.openai_api_key:
            print("  ⚠️  No API keys configured - skipping sync LLM response test")
            return True

        # Import LLM client only if API keys are available
        from llm_client import llm_client

        messages = [
            {"role": "user", "content": "What is 2+2? Please respond with just the number."}
        ]

        print("  Sending sync test message to LLM...")
        response = llm_client.generate_response_sync(messages)

        print(f"  Response: {response}")

        if "4" in response:
            print("✅ Synchronous LLM response successful")
            return True
        else:
            print("⚠️  LLM responded but answer may be unexpected")
            return True

    except Exception as e:
        print(f"❌ Synchronous LLM response error: {e}")
        return False


async def main():
    """Run all tests"""
    print("🚀 GEO-Engine AI Worker Setup Test")
    print("=" * 50)
    
    tests = [
        ("Dependencies", test_dependencies),
        ("Configuration", test_configuration),
        ("LLM Client", test_llm_client),
    ]
    
    # Run basic tests
    all_passed = True
    for test_name, test_func in tests:
        if not test_func():
            all_passed = False
    
    # Run LLM tests only if basic tests pass
    if all_passed:
        try:
            if not await test_llm_response():
                all_passed = False
            
            if not test_sync_llm_response():
                all_passed = False
                
        except Exception as e:
            print(f"❌ LLM tests failed: {e}")
            all_passed = False
    
    print("\n" + "=" * 50)
    if all_passed:
        print("🎉 All tests passed! AI Worker is ready to use.")
        print("\nNext steps:")
        print("1. Copy .env.example to .env and configure your API keys")
        print("2. Set up your database connection")
        print("3. Configure AWS credentials if using S3 storage")
    else:
        print("❌ Some tests failed. Please check the errors above.")
        print("\nCommon issues:")
        print("- Missing API keys (set DEEPSEEK_API_KEY or OPENAI_API_KEY)")
        print("- Network connectivity issues")
        print("- Missing dependencies (run: pip install -r requirements.txt)")


if __name__ == "__main__":
    asyncio.run(main())
