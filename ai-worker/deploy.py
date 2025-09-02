#!/usr/bin/env python3
"""
Deployment script for the Imprintly AI Worker
Handles environment setup, dependency installation, and service deployment
"""

import os
import sys
import subprocess
import argparse
from pathlib import Path

def run_command(command, description):
    """Run a shell command and handle errors"""
    print(f"🔧 {description}...")
    try:
        result = subprocess.run(command, shell=True, check=True, capture_output=True, text=True)
        print(f"✅ {description} completed successfully")
        return result.stdout
    except subprocess.CalledProcessError as e:
        print(f"❌ {description} failed:")
        print(f"Error: {e.stderr}")
        return None

def check_python_version():
    """Check if Python version is compatible"""
    print("🐍 Checking Python version...")
    version = sys.version_info
    if version.major == 3 and version.minor >= 11:
        print(f"✅ Python {version.major}.{version.minor}.{version.micro} is compatible")
        return True
    else:
        print(f"❌ Python {version.major}.{version.minor}.{version.micro} is not compatible")
        print("Required: Python 3.11 or higher")
        return False

def setup_virtual_environment():
    """Set up Python virtual environment"""
    venv_path = Path("venv")
    
    if venv_path.exists():
        print("📦 Virtual environment already exists")
        return True
    
    return run_command("python -m venv venv", "Creating virtual environment") is not None

def install_dependencies():
    """Install Python dependencies"""
    if os.name == 'nt':  # Windows
        pip_command = "venv\\Scripts\\pip install -r requirements.txt"
    else:  # Unix/Linux/macOS
        pip_command = "venv/bin/pip install -r requirements.txt"
    
    return run_command(pip_command, "Installing dependencies") is not None

def create_env_template():
    """Create .env template file"""
    env_template = """# Imprintly AI Worker Environment Configuration

# Database Configuration
SUPABASE_URL=your_supabase_url_here
SUPABASE_SERVICE_KEY=your_supabase_service_key_here

# AWS Configuration
AWS_ACCESS_KEY_ID=your_aws_access_key_here
AWS_SECRET_ACCESS_KEY=your_aws_secret_key_here
AWS_REGION=us-east-1
SQS_QUEUE_URL=your_sqs_queue_url_here

# DeepSeek Configuration
DEEPSEEK_API_KEY=your_deepseek_api_key_here
DEEPSEEK_BASE_URL=https://api.deepseek.com
DEEPSEEK_MODEL=deepseek-chat
DEEPSEEK_TEMPERATURE=0.7
DEEPSEEK_MAX_TOKENS=4000

# Worker Configuration
MAX_CONCURRENT_JOBS=5
JOB_TIMEOUT_SECONDS=300
MAX_RETRIES=3
POLL_INTERVAL_SECONDS=20
MAX_MESSAGES_PER_POLL=10

# Rate Limiting
DEEPSEEK_RATE_LIMIT_PER_MINUTE=60

# Logging Configuration
LOG_LEVEL=INFO

# Monitoring
CLOUDWATCH_NAMESPACE=Imprintly/AIWorker
ENABLE_METRICS=true

# Content Generation Settings
DEFAULT_ARTICLE_LENGTH=medium
ENABLE_CONTENT_VALIDATION=true
MIN_WORD_COUNT=300
MAX_WORD_COUNT=3000
"""
    
    env_file = Path(".env")
    if not env_file.exists():
        with open(env_file, 'w') as f:
            f.write(env_template)
        print("✅ Created .env template file")
        print("📝 Please edit .env with your actual configuration values")
        return True
    else:
        print("📄 .env file already exists")
        return True

def run_tests():
    """Run the test suite"""
    if os.name == 'nt':  # Windows
        python_command = "venv\\Scripts\\python test_ai_worker.py"
    else:  # Unix/Linux/macOS
        python_command = "venv/bin/python test_ai_worker.py"
    
    return run_command(python_command, "Running tests") is not None

def deploy_local():
    """Deploy for local development"""
    print("🚀 Deploying AI Worker for local development...")
    
    steps = [
        ("Python version check", check_python_version),
        ("Virtual environment setup", setup_virtual_environment),
        ("Dependencies installation", install_dependencies),
        ("Environment template creation", create_env_template),
    ]
    
    for step_name, step_func in steps:
        if not step_func():
            print(f"❌ Deployment failed at: {step_name}")
            return False
    
    print("\n🎉 Local deployment completed successfully!")
    print("\n📋 Next steps:")
    print("1. Edit the .env file with your actual configuration values")
    print("2. Run tests: python test_ai_worker.py")
    print("3. Run examples: python comprehensive_example.py")
    print("4. Start the worker: python -m src.worker.main")
    
    return True

def deploy_docker():
    """Deploy using Docker"""
    print("🐳 Deploying AI Worker with Docker...")
    
    # Check if Docker is available
    if run_command("docker --version", "Checking Docker availability") is None:
        return False
    
    # Build Docker image
    if run_command("docker build -t geo-engine-ai-worker .", "Building Docker image") is None:
        return False
    
    print("✅ Docker deployment completed!")
    print("\n📋 To run the container:")
    print("docker run --env-file .env geo-engine-ai-worker")
    
    return True

def main():
    """Main deployment function"""
    parser = argparse.ArgumentParser(description="Deploy GEO-Engine AI Worker")
    parser.add_argument(
        "--mode",
        choices=["local", "docker", "test"],
        default="local",
        help="Deployment mode (default: local)"
    )
    
    args = parser.parse_args()
    
    print("🚀 GEO-Engine AI Worker Deployment")
    print("=" * 40)
    
    if args.mode == "local":
        success = deploy_local()
    elif args.mode == "docker":
        success = deploy_docker()
    elif args.mode == "test":
        success = run_tests()
    
    if success:
        print(f"\n✅ {args.mode.title()} deployment successful!")
        return 0
    else:
        print(f"\n❌ {args.mode.title()} deployment failed!")
        return 1

if __name__ == "__main__":
    sys.exit(main())
