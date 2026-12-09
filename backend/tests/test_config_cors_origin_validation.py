import pytest
from pydantic import ValidationError

from app.core.config import Settings


def _production_settings(**overrides):
    values = {
        "ENV": "production",
        "JWT_SECRET": "x" * 32,
        "DATABASE_URL": "postgresql://db.example/solix",
        "ALLOWED_ORIGINS": ["https://app.example.com"],
    }
    values.update(overrides)
    return values


@pytest.mark.parametrize(
    "origin",
    [
        "https://app.example.com/path",
        "https://app.example.com/?next=/dashboard",
        "https://user:pass@app.example.com",
    ],
)
def test_production_rejects_non_origin_cors_values(origin):
    with pytest.raises(ValidationError, match="ALLOWED_ORIGINS"):
        Settings(**_production_settings(ALLOWED_ORIGINS=[origin]))


def test_production_accepts_origin_with_optional_root_slash():
    settings = Settings(**_production_settings(ALLOWED_ORIGINS=["https://app.example.com/"]))
    assert settings.ALLOWED_ORIGINS == ["https://app.example.com/"]
