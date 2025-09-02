"""
Configuration settings for the Imprintly AI Worker
"""

from pydantic_settings import BaseSettings
from typing import Optional
import os

class WorkerSettings(BaseSettings):
    """AI Worker configuration settings"""
    
    # Database Configuration
    supabase_url: str
    supabase_service_key: str
    database_url: Optional[str] = None
    
    # AWS Configuration
    aws_access_key_id: str
    aws_secret_access_key: str
    aws_region: str = "us-east-1"
    sqs_queue_url: str
    
    # DeepSeek Configuration
    deepseek_api_key: str
    deepseek_base_url: str = "https://api.deepseek.com"
    deepseek_model: str = "deepseek-chat"
    deepseek_temperature: float = 0.7
    deepseek_max_tokens: int = 4000

    # Legacy OpenAI compatibility
    openai_api_key: Optional[str] = None
    openai_base_url: Optional[str] = None
    
    # Worker Configuration
    max_concurrent_jobs: int = 5
    job_timeout_seconds: int = 300  # 5 minutes
    max_retries: int = 3
    poll_interval_seconds: int = 20
    max_messages_per_poll: int = 10
    
    # Rate Limiting
    deepseek_rate_limit_per_minute: int = 60
    
    # Logging Configuration
    log_level: str = "INFO"
    
    # Monitoring
    cloudwatch_namespace: str = "Imprintly/AIWorker"
    enable_metrics: bool = True
    
    # Content Generation Settings
    default_article_length: str = "medium"  # short, medium, long
    enable_content_validation: bool = True
    min_word_count: int = 300
    max_word_count: int = 3000
    
    class Config:
        env_file = ".env"
        case_sensitive = False
        
    def __init__(self, **kwargs):
        super().__init__(**kwargs)

        # Set log level based on environment
        if os.getenv("PYTHON_ENV") == "development":
            self.log_level = "DEBUG"

        # Set OpenAI compatibility values for DeepSeek
        if not self.openai_api_key:
            self.openai_api_key = self.deepseek_api_key
        if not self.openai_base_url:
            self.openai_base_url = self.deepseek_base_url

# Create global settings instance
worker_settings = WorkerSettings()

# Validate required settings
def validate_worker_settings():
    """Validate that all required settings are present"""
    required_settings = [
        "supabase_url",
        "supabase_service_key",
        "aws_access_key_id",
        "aws_secret_access_key",
        "sqs_queue_url",
        "deepseek_api_key",
    ]
    
    missing_settings = []
    for setting in required_settings:
        if not getattr(worker_settings, setting, None):
            missing_settings.append(setting.upper())
    
    if missing_settings:
        raise ValueError(
            f"Missing required environment variables: {', '.join(missing_settings)}"
        )

# Validate settings on import
validate_worker_settings()
