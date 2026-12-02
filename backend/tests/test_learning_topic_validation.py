from pydantic import ValidationError
import pytest

from app.routers.learning import AskTutorRequest, QuizRequest


@pytest.mark.parametrize("model", [AskTutorRequest, QuizRequest])
def test_learning_requests_reject_unsupported_topics(model):
    with pytest.raises(ValidationError):
        model(topic="Unsupported Topic")


@pytest.mark.parametrize("model", [AskTutorRequest, QuizRequest])
def test_learning_requests_trim_supported_topics(model):
    request = model(topic=" GST ")
    assert request.topic == "GST"
