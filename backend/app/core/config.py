"""Centralized configuration. Production secrets must come from environment variables."""
from pydantic import model_validator
from pydantic_settings import BaseSettings
from typing import List
from urllib.parse import urlparse


SUPPORTED_ENVIRONMENTS = {"dev", "development", "test", "staging", "prod", "production"}


class Settings(BaseSettings):
    # No default: deployments must deliberately choose their operating mode.
    ENV: str
    ALLOWED_ORIGINS: List[str] = ["http://localhost:3000"]
    DATABASE_URL: str = "postgresql://solix:solix@localhost:5432/solix_finance_ai"
    REDIS_URL: str = "redis://localhost:6379/0"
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
    def validate_environment_and_secrets(self):
        environment = self.ENV.strip().lower()
        if environment not in SUPPORTED_ENVIRONMENTS:
            raise ValueError(
                "ENV must be explicitly set to one of: "
                + ", ".join(sorted(SUPPORTED_ENVIRONMENTS))
            )
        self.ENV = environment

        if environment in {"prod", "production"}:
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
        if self.JWT_ALGORITHM not in {"HS256", "HS384", "HS512"}:
            raise ValueError("JWT_ALGORITHM must be one of HS256, HS384, or HS512.")
        if self.JWT_EXPIRE_MINUTES <= 0:
            raise ValueError("JWT_EXPIRE_MINUTES must be positive.")
        return self

    class Config:
        env_file = ".env"


settings = Settings()
