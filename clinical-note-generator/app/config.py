"""Configuration settings for the clinical note generator."""

from pydantic_settings import BaseSettings
from typing import Optional


class Settings(BaseSettings):
    """Application settings loaded from environment variables."""

    # AWS Bedrock Configuration
    aws_region: str = "us-east-1"
    aws_access_key_id: Optional[str] = None
    aws_secret_access_key: Optional[str] = None
    bedrock_model_id: str = "anthropic.claude-3-sonnet-20240229-v1:0"

    # LLM Parameters
    llm_max_tokens: int = 2000
    llm_temperature: float = 0.3  # Lower temperature for clinical accuracy

    # Application Settings
    app_name: str = "Clinical Note Generator"
    app_version: str = "0.1.0"
    debug: bool = False

    # Audit Log Settings
    audit_log_enabled: bool = True
    audit_log_path: str = "audit_logs"

    class Config:
        env_file = ".env"
        case_sensitive = False


# Global settings instance
settings = Settings()
