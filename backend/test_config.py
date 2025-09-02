"""
Simple configuration test
"""

import os
import sys
from pathlib import Path

# Add src to path
sys.path.insert(0, str(Path(__file__).parent / "src"))

def test_config():
    print("🔍 Testing configuration loading...")
    
    # Check environment variables
    print(f"NODE_ENV: {os.getenv('NODE_ENV')}")
    print(f"PYTHON_ENV: {os.getenv('PYTHON_ENV')}")
    print(f"NEXT_PUBLIC_SUPABASE_URL: {os.getenv('NEXT_PUBLIC_SUPABASE_URL')}")
    print(f"DEEPSEEK_API_KEY: {'***' if os.getenv('DEEPSEEK_API_KEY') else 'Not set'}")
    
    try:
        from src.core.config import settings
        
        print(f"\nSettings loaded:")
        print(f"  Debug mode: {settings.debug}")
        print(f"  App name: {settings.app_name}")
        print(f"  Supabase URL: {settings.supabase_url}")
        print(f"  DeepSeek API key: {'***' if settings.deepseek_api_key else 'Not set'}")
        print(f"  CORS origins: {settings.backend_cors_origins}")
        
        return True
        
    except Exception as e:
        print(f"❌ Configuration error: {e}")
        return False

if __name__ == "__main__":
    test_config()
