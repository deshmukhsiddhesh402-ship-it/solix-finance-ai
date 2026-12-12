"""Regression tests for fail-closed runtime environment configuration."""
import pytest
from pydantic import ValidationError

from app.core.config import Settings


def test_settings_reject_missing_environment(monkeypatch):
    monkeypatch.delenv("ENV", raising=False)

    with pytest.raises(ValidationError):
        Settings(_env_file=None)


@pytest.mark.parametrize("environment", ["", "production-like", "prodution", "unknown"])
def test_settings_reject_unsupported_environment(environment):
    with pytest.raises(ValidationError, match="ENV must be explicitly set"):
        Settings(_env_file=None, ENV=environment)


@pytest.mark.parametrize("environment", ["dev", "development", "test", "staging", "prod", "production"])
def test_settings_accept_only_documented_environment_names(environment):
    if environment in {"prod", "production"}:
        settings = Settings(
            _env_file=None,
            ENV=environment,
            JWT_SECRET="a-production-test-secret-with-at-least-32-characters",
            DATABASE_URL="postgresql://solix:secure-password@db:5432/solix",
            ALLOWED_ORIGINS=["https://app.example.com"],
        )
    else:
        settings = Settings(_env_file=None, ENV=environment)

    assert settings.ENV == environment


def test_production_still_rejects_weak_jwt_secret():
    with pytest.raises(ValidationError, match="JWT_SECRET"):
        Settings(
            _env_file=None,
            ENV="production",
            JWT_SECRET="too-short",
            DATABASE_URL="postgresql://solix:secure-password@db:5432/solix",
            ALLOWED_ORIGINS=["https://app.example.com"],
        )
