from types import SimpleNamespace

import pytest
from fastapi import HTTPException

from app.services import perplexity_service


def test_extract_sources_deduplicates_search_results_and_citations():
    output = [
        SimpleNamespace(type="search_results", results=[
            SimpleNamespace(url="https://example.com/a", title="Example", snippet="A source"),
            SimpleNamespace(url="javascript:alert(1)", title="Unsafe"),
        ]),
        SimpleNamespace(type="message", content=[
            SimpleNamespace(annotations=[
                SimpleNamespace(url="https://example.com/a", title="Duplicate"),
                SimpleNamespace(url="https://example.com/b", title="Second"),
            ])
        ]),
    ]
    sources = perplexity_service.extract_sources(output)
    assert [source["url"] for source in sources] == [
        "https://example.com/a", "https://example.com/b"
    ]


def test_research_requires_server_api_key(monkeypatch):
    monkeypatch.setattr(perplexity_service.settings, "PERPLEXITY_API_KEY", "")
    with pytest.raises(HTTPException) as error:
        perplexity_service.run_web_research("What changed in GST?")
    assert error.value.status_code == 503


def test_research_uses_official_sdk_and_returns_output_text(monkeypatch):
    monkeypatch.setattr(perplexity_service.settings, "PERPLEXITY_API_KEY", "test-only")
    calls = {}

    class FakeClient:
        def __init__(self, **kwargs):
            calls["client"] = kwargs
        def close(self):
            calls["closed"] = True
        class responses:
            @staticmethod
            def create(**kwargs):
                calls["request"] = kwargs
                return SimpleNamespace(
                    output_text="A web-grounded answer.",
                    model="openai/gpt-5.6-sol",
                    id="resp_test",
                    output=[],
                )

    monkeypatch.setattr(perplexity_service, "_make_client", lambda: FakeClient())
    result = perplexity_service.run_web_research(
        "Current GST update?", effort="medium",
        history=[{"role": "user", "content": "Prior question"}],
    )
    assert result["answer"] == "A web-grounded answer."
    assert calls["request"]["effort"] == "medium"
    assert calls["request"]["tools"] == [{"type": "web_search"}]
    assert calls["request"]["input"][-1] == {"role": "user", "content": "Current GST update?"}
    assert calls["closed"] is True


def test_research_maps_rate_limit_and_retry_after(monkeypatch):
    monkeypatch.setattr(perplexity_service.settings, "PERPLEXITY_API_KEY", "test-only")

    class FakeResponse:
        status_code = 429
        headers = {"retry-after": "12"}

    class FakeError(Exception):
        status_code = 429
        response = FakeResponse()

    class FakeClient:
        def close(self): pass
        class responses:
            @staticmethod
            def create(**kwargs):
                raise FakeError()

    monkeypatch.setattr(perplexity_service, "_make_client", lambda: FakeClient())
    with pytest.raises(HTTPException) as error:
        perplexity_service.run_web_research("Latest GST update")
    assert error.value.status_code == 429
    assert error.value.headers["Retry-After"] == "12"
