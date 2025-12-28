"""Configuration management using Pydantic Settings."""
from pydantic_settings import BaseSettings
from pathlib import Path
from dotenv import dotenv_values

# Get the absolute path to .env file
env_path = Path(__file__).parent.parent / ".env"

# Load environment variables from .env file
env_vars = dotenv_values(dotenv_path=env_path)


class Settings(BaseSettings):
    """Application settings loaded from environment variables."""
    
    # Database
    DATABASE_URL: str = env_vars.get("DATABASE_URL", "postgresql+asyncpg://user:password@localhost/tododb")
    
    # Clerk Authentication
    CLERK_SECRET_KEY: str = env_vars.get("CLERK_SECRET_KEY", "")
    CLERK_PUBLISHABLE_KEY: str = env_vars.get("CLERK_PUBLISHABLE_KEY", "")
    CLERK_JWT_VERIFICATION_KEY: str = env_vars.get("CLERK_JWT_VERIFICATION_KEY", "")
    CLERK_API_URL: str = env_vars.get("CLERK_API_URL", "https://api.clerk.com/v1")
    
    # AI
    ANTHROPIC_API_KEY: str = env_vars.get("ANTHROPIC_API_KEY", "")
    
    # Groq
    GROQ_API_KEY: str = env_vars.get("GROQ_API_KEY", "")
    GROQ_MODEL: str = env_vars.get("GROQ_MODEL", "openai/gpt-oss-120b")
    GROQ_TEMPERATURE: float = float(env_vars.get("GROQ_TEMPERATURE", "1.0"))
    GROQ_MAX_TOKENS: int = int(env_vars.get("GROQ_MAX_TOKENS", "8192"))
    GROQ_TOP_P: float = float(env_vars.get("GROQ_TOP_P", "1.0"))
    GROQ_REASONING_EFFORT: str = env_vars.get("GROQ_REASONING_EFFORT", "medium")
    
    # App
    APP_ENV: str = env_vars.get("APP_ENV", "development")
    DEV_MODE: bool = env_vars.get("DEV_MODE", "true").lower() == "true"
    CORS_ORIGINS_STR: str = env_vars.get("CORS_ORIGINS", "http://localhost:3000,http://localhost:5173")
    API_V1_PREFIX: str = env_vars.get("API_V1_PREFIX", "/api/v1")
    
    # Security
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 30

    @property
    def CORS_ORIGINS(self) -> list[str]:
        """Parse CORS origins from string."""
        return [origin.strip() for origin in self.CORS_ORIGINS_STR.split(",")]


settings = Settings()
