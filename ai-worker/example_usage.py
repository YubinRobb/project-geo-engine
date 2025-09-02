"""
Example usage of the GEO-Engine AI Worker with DeepSeek integration
This script demonstrates basic usage patterns for the AI worker
"""

import asyncio
import os
from pathlib import Path
import sys

# Add current directory to path
sys.path.insert(0, str(Path(__file__).parent))

# Load environment variables from .env file
from dotenv import load_dotenv
load_dotenv()

# Set default values only if not already set
os.environ.setdefault("ENVIRONMENT", "development")
os.environ.setdefault("LOG_LEVEL", "INFO")


async def basic_chat_example():
    """Basic chat example with DeepSeek"""
    print("🤖 Basic Chat Example")
    print("-" * 30)
    
    try:
        from llm_client import llm_client
        
        # Simple conversation
        messages = [
            {"role": "user", "content": "Hello! Can you tell me about geographic information systems?"}
        ]
        
        print("User: Hello! Can you tell me about geographic information systems?")
        print("AI: ", end="", flush=True)
        
        response = await llm_client.generate_response(messages)
        print(response)
        
    except Exception as e:
        print(f"❌ Error: {e}")
        print("💡 Make sure to set your DEEPSEEK_API_KEY in the environment")


async def system_prompt_example():
    """Example with system prompt for specialized responses"""
    print("\n🌍 Geography Expert Example")
    print("-" * 30)
    
    try:
        from llm_client import llm_client
        
        system_prompt = """You are a geography and GIS expert. Provide detailed, 
        technical responses about geographic information systems, spatial analysis, 
        and cartography. Keep responses informative but concise."""
        
        messages = [
            {"role": "user", "content": "What are the main components of a GIS?"}
        ]
        
        print("User: What are the main components of a GIS?")
        print("GIS Expert: ", end="", flush=True)
        
        response = await llm_client.generate_response(
            messages, 
            system_prompt=system_prompt,
            temperature=0.3  # Lower temperature for more focused responses
        )
        print(response)
        
    except Exception as e:
        print(f"❌ Error: {e}")


def sync_example():
    """Synchronous usage example"""
    print("\n⚡ Synchronous Example")
    print("-" * 30)
    
    try:
        from llm_client import llm_client
        
        messages = [
            {"role": "user", "content": "What is the difference between raster and vector data in GIS?"}
        ]
        
        print("User: What is the difference between raster and vector data in GIS?")
        print("AI: ", end="", flush=True)
        
        response = llm_client.generate_response_sync(messages)
        print(response)
        
    except Exception as e:
        print(f"❌ Error: {e}")


async def multi_turn_conversation():
    """Multi-turn conversation example"""
    print("\n💬 Multi-turn Conversation Example")
    print("-" * 30)
    
    try:
        from llm_client import llm_client
        
        # Build conversation history
        conversation = []
        
        # First message
        user_msg1 = "What is spatial analysis?"
        conversation.append({"role": "user", "content": user_msg1})
        
        print(f"User: {user_msg1}")
        print("AI: ", end="", flush=True)
        
        response1 = await llm_client.generate_response(conversation)
        print(response1)
        
        # Add AI response to conversation
        conversation.append({"role": "assistant", "content": response1})
        
        # Follow-up question
        user_msg2 = "Can you give me a specific example of spatial analysis in urban planning?"
        conversation.append({"role": "user", "content": user_msg2})
        
        print(f"\nUser: {user_msg2}")
        print("AI: ", end="", flush=True)
        
        response2 = await llm_client.generate_response(conversation)
        print(response2)
        
    except Exception as e:
        print(f"❌ Error: {e}")


def configuration_example():
    """Show configuration information"""
    print("\n⚙️ Configuration Example")
    print("-" * 30)
    
    try:
        from config import config
        from llm_client import llm_client
        
        print(f"Environment: {config.environment}")
        print(f"Log Level: {config.log_level}")
        
        if config.deepseek_api_key or config.openai_api_key:
            model_info = llm_client.model_info
            print(f"LLM Provider: {model_info['provider']}")
            print(f"Model: {model_info['model']}")
            print(f"Base URL: {model_info['base_url']}")
        else:
            print("⚠️  No API keys configured")
            
        print(f"Worker Concurrency: {config.worker_concurrency}")
        print(f"Rate Limit: {config.rate_limit_requests_per_minute} requests/minute")
        
    except Exception as e:
        print(f"❌ Error: {e}")


async def main():
    """Run all examples"""
    print("🚀 GEO-Engine AI Worker Examples")
    print("=" * 50)
    
    # Show configuration first
    configuration_example()
    
    # Check if API keys are configured
    from config import config
    
    if not config.deepseek_api_key and not config.openai_api_key:
        print("\n❌ No API keys configured!")
        print("To run these examples:")
        print("1. Get a DeepSeek API key from https://platform.deepseek.com/")
        print("2. Set environment variable: DEEPSEEK_API_KEY=your_key_here")
        print("3. Or edit this file and replace 'your_deepseek_api_key_here' with your actual key")
        return
    
    # Run async examples
    await basic_chat_example()
    await system_prompt_example()
    await multi_turn_conversation()
    
    # Run sync example
    sync_example()
    
    print("\n🎉 Examples completed!")
    print("\nNext steps:")
    print("- Explore the config.py file for more configuration options")
    print("- Check out llm_client.py for advanced usage patterns")
    print("- Build your own LangGraph workflows for complex AI tasks")


if __name__ == "__main__":
    asyncio.run(main())
