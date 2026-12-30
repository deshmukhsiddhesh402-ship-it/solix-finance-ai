from types import SimpleNamespace

import httpx
import pytest
from fastapi import HTTPException

from app.services import tavily_service


def test_extract_sources_deduplicates_and_rejects_unsafe_urls():
    results = [
        {"url": "https://example.com/a", "title": "Example", "content": "A source"},
        {"url": "javascript:alert(1)", "title": "Unsafe", "content": "No"},
        {"url": "https://example.com/a", "title": "Duplicate"},
        {"url": "https://example.com/b", "title": "Second", "published_date": "2026-12-01"},
    ]
    sources = tavily_service.extract_sources(results)
    assert [source["url"] for source in sources] == [
        "https://example.com/a", "https://example.com/b"
    ]
    assert sources[0]["snippet"] == "A source"
    assert sources[1]["date"] == "2026-12-01"


def test_research_requires_server_api_key(monkeypatch):
    monkeypatch.setattr(tavily_service.settings, "TAVILY_API_KEY", "")
    with pytest.raises(HTTPException) as error:
        tavily_service.run_web_research("What changed in GST?")
    assert error.value.status_code == 503


def test_research_posts_basic_search_and_returns_sources(monkeypatch):
    monkeypatch.setattr(tavily_service.settings, "TAVILY_API_KEY", "test-only")
    calls = {}

    class FakeResponse:
        def raise_for_status(self):
            pass

        def json(self):
            return {
                "request_id": "req_test",
                "answer": "A sourced answer.",
                "results": [
                    {"url": "https://example.com/gst", "title": "GST update", "content": "Official update"},
                ],
            }

    class FakeClient:
        def __init__(self, **kwargs):
            calls["timeout"] = kwargs["timeout"]

        def __enter__(self):
            return self

        def __exit__(self, *args):
            return False

        def post(self, url, headers, json):
            calls.update(url=url, headers=headers, json=json)
            return FakeResponse()

    monkeypatch.setattr(tavily_service.httpx, "Client", FakeClient)
    result = tavily_service.run_web_research(
        "Latest GST update?",
        history=[{"role": "user", "content": "I run a small business"}],
    )
    assert result["answer"] == "A sourced answer."
    assert result["response_id"] == "req_test"
    assert result["sources"][0]["url"] == "https://example.com/gst"
    assert calls["json"]["search_depth"] == "basic"
    assert calls["json"]["include_answer"] is True
    assert calls["headers"]["Authorization"] == "Bearer test-only"
    assert "Current question: Latest GST update?" in calls["json"]["query"]


def test_research_maps_rate_limit_and_retry_after(monkeypatch):
    monkeypatch.setattr(tavily_service.settings, "TAVILY_API_KEY", "test-only")

    class FakeResponse:
        status_code = 429
        headers = {"retry-after": "12"}

    class FakeClient:
        def __init__(self, **kwargs):
            pass

        def __enter__(self):
            return self

        def __exit__(self, *args):
            return False

        def post(self, *args, **kwargs):
            request = httpx.Request("POST", tavily_service.TAVILY_SEARCH_URL)
            raise httpx.HTTPStatusError("rate limited", request=request, response=FakeResponse())

    monkeypatch.setattr(tavily_service.httpx, "Client", FakeClient)
    with pytest.raises(HTTPException) as error:
        tavily_service.run_web_research("Latest GST update")
    assert error.value.status_code == 429
    assert error.value.headers["Retry-After"] == "12"
