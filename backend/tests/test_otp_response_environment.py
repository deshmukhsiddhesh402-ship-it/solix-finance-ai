"""OTP responses must never disclose codes outside explicit local development."""
import pytest

import app.routers.auth as auth_router


def _request_otp():
    return auth_router.request_otp(
        auth_router.OtpRequestBody(email="otp-environment@example.com")
    )


@pytest.mark.parametrize("environment", ["development", "dev"])
def test_dev_otp_is_available_only_in_explicit_development(monkeypatch, environment):
    monkeypatch.setattr(auth_router.settings, "ENV", environment)
    monkeypatch.setattr(auth_router, "generate_otp", lambda email: "123456")
    monkeypatch.setattr(
        auth_router, "send_otp_via_email_or_sms", lambda email, otp: None
    )

    response = _request_otp()

    assert response["dev_otp"] == "123456"


@pytest.mark.parametrize("environment", ["test", "staging", "prod", "production"])
def test_otp_response_never_discloses_code_outside_development(monkeypatch, environment):
    monkeypatch.setattr(auth_router.settings, "ENV", environment)
    monkeypatch.setattr(auth_router, "generate_otp", lambda email: "123456")
    monkeypatch.setattr(
        auth_router, "send_otp_via_email_or_sms", lambda email, otp: None
    )

    response = _request_otp()

    assert response == {
        "message": "If the address is eligible, an OTP will be sent."
    }
    assert "dev_otp" not in response
