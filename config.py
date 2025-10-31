"""
Configuration settings for Job Application Automation System
"""
from pydantic_settings import BaseSettings
from typing import List, Optional
from dotenv import load_dotenv

load_dotenv()


class DatabaseSettings(BaseSettings):
    """Database configuration"""
    database_url: str = "postgresql://user:password@localhost:5432/job_applications"
    mongodb_url: Optional[str] = None
    enable_postgresql: bool = True
    pool_size: int = 20
    max_overflow: int = 40

    class Config:
        env_prefix = "DB_"


class EmailSettings(BaseSettings):
    """Email provider configuration"""
    # Gmail API
    gmail_enabled: bool = True
    gmail_credentials_file: str = "credentials.json"
    gmail_token_file: str = "token.pickle"
    
    # IMAP Settings
    imap_enabled: bool = False
    imap_server: str = "imap.gmail.com"
    imap_port: int = 993
    imap_email: Optional[str] = None
    imap_password: Optional[str] = None
    
    # Email monitoring
    check_interval_minutes: int = 30
    max_emails_per_check: int = 10
    email_fetch_days: int = 7

    class Config:
        env_prefix = "EMAIL_"


class ResumeSettings(BaseSettings):
    """Resume parsing configuration"""
    supported_formats: List[str] = ["pdf", "docx", "doc", "txt"]
    max_file_size_mb: int = 10
    resume_storage_path: str = "./storage/resumes"
    vector_embedding_model: str = "all-MiniLM-L6-v2"

    class Config:
        env_prefix = "RESUME_"


class MatchingSettings(BaseSettings):
    """Job matching algorithm configuration"""
    min_confidence_threshold: float = 0.70  # 70%
    skill_match_weight: float = 0.40
    experience_match_weight: float = 0.30
    role_alignment_weight: float = 0.30
    semantic_similarity_threshold: float = 0.65
    enable_semantic_matching: bool = True

    class Config:
        env_prefix = "MATCHING_"


class ApplicationSettings(BaseSettings):
    """Application sending configuration"""
    require_manual_approval: bool = False  # Safety feature
    batch_send_enabled: bool = False
    batch_send_time: str = "09:00"  # 9 AM
    max_applications_per_day: int = 5
    rate_limit_seconds: int = 5  # Seconds between emails
    include_resume_attachment: bool = True
    use_llm_cover_letter: bool = True

    class Config:
        env_prefix = "APP_"


class LLMSettings(BaseSettings):
    """LLM provider configuration for cover letter generation"""
    provider: str = "anthropic"  # "openai" or "anthropic"
    anthropic_api_key: Optional[str] = None
    openai_api_key: Optional[str] = None
    model: str = "claude-3-sonnet-20240229"  # For Anthropic
    temperature: float = 0.7
    max_tokens: int = 500

    class Config:
        env_prefix = "LLM_"


class UserPreferences(BaseSettings):
    """User preferences and filters"""
    company_whitelist: List[str] = []  # Empty = all allowed
    company_blacklist: List[str] = []
    job_title_include: List[str] = []  # Empty = all allowed
    job_title_exclude: List[str] = []
    skills_filter: List[str] = []
    min_experience_years: int = 0
    exclude_remote_positions: bool = False
    exclude_relocation_required: bool = False

    class Config:
        env_prefix = "USER_"


class SecuritySettings(BaseSettings):
    """Security and compliance settings"""
    secret_key: str = "your-secret-key-change-in-production"
    enable_encryption: bool = True
    log_all_applications: bool = True
    log_retention_days: int = 90
    compliance_mode: str = "standard"  # "standard", "hipaa", "pci"

    class Config:
        env_prefix = "SECURITY_"


class Settings(BaseSettings):
    """Main application settings combining all modules"""
    app_name: str = "Job Application Automation System"
    app_version: str = "1.0.0"
    debug: bool = False
    environment: str = "development"  # "development", "staging", "production"
    
    # Sub-settings
    database: DatabaseSettings = DatabaseSettings()
    email: EmailSettings = EmailSettings()
    resume: ResumeSettings = ResumeSettings()
    matching: MatchingSettings = MatchingSettings()
    application: ApplicationSettings = ApplicationSettings()
    llm: LLMSettings = LLMSettings()
    user_preferences: UserPreferences = UserPreferences()
    security: SecuritySettings = SecuritySettings()
    
    # API Settings
    api_host: str = "0.0.0.0"
    api_port: int = 8000
    api_base_url: str = "http://localhost:8000"
    
    # Logging
    log_level: str = "INFO"
    log_file: str = "./logs/application.log"

    class Config:
        env_file = ".env"
        env_nested_delimiter = "__"
        case_sensitive = False


# Singleton instance
settings = Settings()
