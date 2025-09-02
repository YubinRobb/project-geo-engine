"""
Configuration settings for the Imprintly backend
"""

from pydantic_settings import BaseSettings
from pydantic import validator, Field
from typing import List, Optional, Union
import os
from dotenv import load_dotenv

# Load environment variables from .env file
load_dotenv()

class Settings(BaseSettings):
    """Application settings"""
    
    # App Configuration
    app_name: str = "Imprintly API"
    version: str = "1.0.0"
    debug: bool = False
    
    # Database Configuration
    supabase_url: Optional[str] = Field(None, env="NEXT_PUBLIC_SUPABASE_URL")
    supabase_anon_key: Optional[str] = Field(None, env="NEXT_PUBLIC_SUPABASE_ANON_KEY")
    supabase_service_key: Optional[str] = Field(None, env="SUPABASE_SERVICE_ROLE_KEY")
    database_url: Optional[str] = None

    # Security Configuration
    secret_key: Optional[str] = None
    algorithm: str = "HS256"
    access_token_expire_minutes: int = 30
    require_email_verification: bool = False

    # AWS Configuration
    aws_access_key_id: Optional[str] = None
    aws_secret_access_key: Optional[str] = None
    aws_region: str = "us-east-1"
    sqs_queue_url: Optional[str] = None
    
    # CORS Configuration
    backend_cors_origins: Union[List[str], str] = ["http://localhost:3000"]
    
    # DeepSeek Configuration
    deepseek_api_key: Optional[str] = None
    deepseek_base_url: str = "https://api.deepseek.com"
    deepseek_model: str = "deepseek-chat"
    deepseek_temperature: float = 0.7
    deepseek_max_tokens: int = 4000

    # Legacy OpenAI compatibility
    openai_api_key: Optional[str] = None
    openai_base_url: Optional[str] = None
    
    # API Configuration
    api_v1_prefix: str = "/api/v1"
    
    # Rate Limiting
    rate_limit_per_minute: int = 60
    
    # Monitoring
    log_level: str = "INFO"

    @validator('backend_cors_origins', pre=True)
    def parse_cors_origins(cls, v):
        """Parse CORS origins from string or list"""
        if isinstance(v, str):
            return [origin.strip() for origin in v.split(",") if origin.strip()]
        return v

    class Config:
        env_file = ".env"
        case_sensitive = False
        extra = "ignore"  # Ignore extra fields from .env file

    def __init__(self, **kwargs):
        super().__init__(**kwargs)

        # Set debug mode based on environment
        if os.getenv("PYTHON_ENV") == "development" or os.getenv("NODE_ENV") == "development":
            self.debug = True

        # Parse CORS origins if provided as comma-separated string
        if isinstance(self.backend_cors_origins, str):
            self.backend_cors_origins = [
                origin.strip()
                for origin in self.backend_cors_origins.split(",")
                if origin.strip()
            ]

        # Set OpenAI compatibility values for DeepSeek
        if not self.openai_api_key and self.deepseek_api_key:
            self.openai_api_key = self.deepseek_api_key
        if not self.openai_base_url and self.deepseek_base_url:
            self.openai_base_url = self.deepseek_base_url

# Create global settings instance
settings = Settings()

# Validate required settings
def validate_settings():
    """Validate that all required settings are present for production"""
    # Only validate in production or when explicitly requested
    if settings.debug:
        return  # Skip validation in debug mode

    required_settings = [
        "supabase_url",
        "supabase_anon_key",
        "supabase_service_key",
        "secret_key",
        "aws_access_key_id",
        "aws_secret_access_key",
        "sqs_queue_url",
        "deepseek_api_key",
    ]

    missing_settings = []
    for setting in required_settings:
        if not getattr(settings, setting, None):
            missing_settings.append(setting.upper())

    if missing_settings:
        raise ValueError(
            f"Missing required environment variables: {', '.join(missing_settings)}"
        )

# Only validate settings in production
if not settings.debug:
    validate_settings()
