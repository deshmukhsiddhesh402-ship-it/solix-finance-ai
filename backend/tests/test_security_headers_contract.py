"""Regression coverage for security response headers."""

from pathlib import Path


MAIN_PY = Path(__file__).parents[1] / "app" / "main.py"


def test_security_headers_deny_cross_domain_policy_files():
    source = MAIN_PY.read_text(encoding="utf-8")
    assert 'response.headers["X-Permitted-Cross-Domain-Policies"] = "none"' in source
