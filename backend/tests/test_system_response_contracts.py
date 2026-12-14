from app.main import health_check, readiness_check
from app.schemas.system import HealthResponse, ReadinessResponse


def test_health_response_contract():
    response = health_check()
    model = HealthResponse.model_validate(response)

    assert model.status == "ok"
    assert model.service == "solix-finance-ai-backend"


def test_readiness_response_contract_without_database_call():
    # The route's success payload is validated independently of the database.
    response = {"status": "ready", "service": "solix-finance-ai-backend", "database": "ok"}
    model = ReadinessResponse.model_validate(response)

    assert model.status == "ready"
    assert model.database == "ok"


def test_health_contract_rejects_unexpected_fields():
    try:
        HealthResponse.model_validate(
            {"status": "ok", "service": "solix-finance-ai-backend", "secret": "should-not-leak"}
        )
    except Exception:
        return
    raise AssertionError("unexpected operational fields must not be accepted")
