"""
Application configuration
"""
from pydantic_settings import BaseSettings
from functools import lru_cache
from typing import List


class Settings(BaseSettings):
    """Application settings"""
    
    # Supabase
    supabase_url: str
    supabase_key: str
    supabase_service_key: str
    
    # OAuth Configuration (optional for now)
    supabase_auth_external_google_client_id: str = ""
    supabase_auth_external_google_secret: str = ""
    supabase_auth_external_apple_client_id: str = ""
    supabase_auth_external_apple_secret: str = ""
    
    # Gmail app password
    email_password: str = ""
    
    # CORS
    cors_origins: str = "http://localhost:3000"
    
    # Environment
    environment: str = "development"
    
    # Server
    host: str = "0.0.0.0"
    port: int = 8000
    reload: bool = True
    
    # API
    api_prefix: str = "/api"
    api_version: str = "1.0.0"
    
    # Frontend
    frontend_url: str = "http://localhost:5173"
    
    # Security
    allowed_hosts: str = "*"
    
    class Config:
        env_file = ".env"
        case_sensitive = False
    
    @property
    def is_production(self) -> bool:
        """Check if running in production"""
        return self.environment.lower() == "production"
    
    @property
    def cors_origins_list(self) -> List[str]:
        """Get CORS origins as a list"""
        return [origin.strip() for origin in self.cors_origins.split(",")]


@lru_cache()
def get_settings() -> Settings:
    """Get cached settings instance"""
    return Settings()
