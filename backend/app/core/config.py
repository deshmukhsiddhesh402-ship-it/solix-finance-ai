"""Centralized configuration. Production secrets must come from environment variables."""
from pydantic import model_validator
from pydantic_settings import BaseSettings
from typing import List
from urllib.parse import urlparse


class Settings(BaseSettings):
    ENV: str = "development"
    ALLOWED_ORIGINS: List[str] = ["http://localhost:3000"]
    DATABASE_URL: str = "postgresql://solix:solix@localhost:5432/solix_finance_ai"
    REDIS_URL: str = "redis://localhost:6379/0"
    MONGODB_URI: str = ""
    MONGODB_DATABASE: str = "solix_finance_ai"
    MONGODB_SERVER_SELECTION_TIMEOUT_MS: int = 3000
    ANTHROPIC_API_KEY: str = ""
    CLAUDE_MODEL: str = "claude-sonnet-4-6"
    VOYAGE_API_KEY: str = ""
    RAZORPAY_KEY_ID: str = ""
    RAZORPAY_KEY_SECRET: str = ""
    RAZORPAY_WEBHOOK_SECRET: str = ""
    JWT_SECRET: str = "change-me-in-production"
    JWT_ALGORITHM: str = "HS256"
    JWT_EXPIRE_MINUTES: int = 60 * 24 * 7

    @model_validator(mode="after")
    def require_production_secrets(self):
        if self.ENV.strip().lower() in {"prod", "production"}:
            if self.JWT_SECRET == "change-me-in-production" or len(self.JWT_SECRET) < 32:
                raise ValueError("Production requires a JWT_SECRET of at least 32 characters.")
            if self.DATABASE_URL == "postgresql://solix:solix@localhost:5432/solix_finance_ai":
                raise ValueError("Production requires an explicitly configured DATABASE_URL.")
            if not self.ALLOWED_ORIGINS or any(not origin.strip() or origin.strip() == "*" for origin in self.ALLOWED_ORIGINS):
                raise ValueError("Production requires explicit ALLOWED_ORIGINS.")
            for origin in self.ALLOWED_ORIGINS:
                parsed = urlparse(origin.strip())
                if parsed.scheme not in {"http", "https"} or not parsed.netloc:
                    raise ValueError("Production ALLOWED_ORIGINS must contain valid HTTP(S) origins.")
                if parsed.hostname in {"localhost", "127.0.0.1", "::1"}:
                    raise ValueError("Production ALLOWED_ORIGINS cannot use localhost.")
        if self.MONGODB_URI and not self.MONGODB_URI.startswith(("mongodb://", "mongodb+srv://")):
            raise ValueError("MONGODB_URI must use mongodb:// or mongodb+srv://.")
        if not self.MONGODB_DATABASE.strip():
            raise ValueError("MONGODB_DATABASE must not be empty.")
        if self.MONGODB_SERVER_SELECTION_TIMEOUT_MS < 500:
            raise ValueError("MONGODB_SERVER_SELECTION_TIMEOUT_MS must be at least 500.")
        if self.JWT_ALGORITHM not in {"HS256", "HS384", "HS512"}:
            raise ValueError("JWT_ALGORITHM must be one of HS256, HS384, or HS512.")
        if self.JWT_EXPIRE_MINUTES <= 0:
            raise ValueError("JWT_EXPIRE_MINUTES must be positive.")
        return self

    class Config:
        env_file = ".env"


settings = Settings()
