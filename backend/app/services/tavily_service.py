"""Tavily-backed external web research for Solix Finance AI.

This service searches public web sources only. It never receives private ledger
rows or uploaded documents, and it does not perform accounting calculations.
"""
from __future__ import annotations

from collections.abc import Mapping
from typing import Any
from urllib.parse import urlparse

import httpx
from fastapi import HTTPException

from app.core.config import settings

TAVILY_SEARCH_URL = "https://api.tavily.com/search"
MAX_HISTORY_TURNS = 12
MAX_HISTORY_CHARS = 24_000
MAX_QUESTION_CHARS = 4_000
REQUEST_TIMEOUT_SECONDS = 30.0


def _value(item: Any, key: str, default: Any = None) -> Any:
    if isinstance(item, Mapping):
        return item.get(key, default)
    return getattr(item, key, default)


def _safe_http_url(value: Any) -> str | None:
    if not isinstance(value, str):
        return None
    parsed = urlparse(value)
    if parsed.scheme not in {"http", "https"} or not parsed.netloc:
        return None
    return value


def extract_sources(results: Any, limit: int = 20) -> list[dict[str, str]]:
    """Return deduplicated, safe HTTP(S) source links from Tavily results."""
    if not isinstance(results, (list, tuple)):
        return []
    sources: dict[str, dict[str, str]] = {}
    for item in results:
        url = _safe_http_url(_value(item, "url"))
        if not url or url in sources:
            continue
        title = _value(item, "title")
        snippet = _value(item, "content")
        published = _value(item, "published_date")
        source = {
            "url": url,
            "title": title.strip() if isinstance(title, str) and title.strip() else url,
        }
        if isinstance(snippet, str) and snippet.strip():
            source["snippet"] = snippet[:1000]
        if isinstance(published, str) and published.strip():
            source["date"] = published
        sources[url] = source
        if len(sources) >= limit:
            break
    return list(sources.values())


def _build_query(question: str, history: list[dict[str, str]]) -> str:
    # Only user-supplied conversation context is included; no account data is
    # queried or appended. Keep the actual search query bounded and readable.
    context = [
        f"user: {turn['content'][:500]}"
        for turn in (history or [])[-8:]
        if turn.get("role") == "user" and turn.get("content")
    ]
    if not context:
        return question.strip()
    return "Conversation context (for disambiguation only):\n" + "\n".join(context) + "\nCurrent question: " + question.strip()


def run_web_research(
    question: str,
    history: list[dict[str, str]] | None = None,
) -> dict[str, Any]:
    if not settings.TAVILY_API_KEY:
        raise HTTPException(
            status_code=503,
            detail="Web research is not configured. Add a free TAVILY_API_KEY to the backend environment.",
        )
    if not isinstance(question, str) or not question.strip() or len(question) > MAX_QUESTION_CHARS:
        raise HTTPException(status_code=422, detail="Question must contain 1 to 4000 characters.")

    turns = history or []
    if len(turns) > MAX_HISTORY_TURNS or sum(len(t.get("content", "")) for t in turns) > MAX_HISTORY_CHARS:
        raise HTTPException(status_code=422, detail="Research conversation is too long. Start a new conversation.")

    payload = {
        "query": _build_query(question, turns),
        "search_depth": "basic",
        "topic": "general",
        "max_results": 8,
        "include_answer": True,
        "include_raw_content": False,
    }
    try:
        with httpx.Client(timeout=REQUEST_TIMEOUT_SECONDS) as client:
            response = client.post(
                TAVILY_SEARCH_URL,
                headers={"Authorization": f"Bearer {settings.TAVILY_API_KEY}"},
                json=payload,
            )
            response.raise_for_status()
            data = response.json()
    except httpx.HTTPStatusError as exc:
        status = exc.response.status_code
        if status == 401 or status == 403:
            raise HTTPException(status_code=502, detail="Tavily rejected the configured API key.") from exc
        if status == 429:
            retry_after = exc.response.headers.get("retry-after")
            raise HTTPException(
                status_code=429,
                detail="Tavily free-tier rate or credit limit reached. Check the Tavily dashboard or retry after the limit resets.",
                headers={"Retry-After": retry_after} if retry_after else None,
            ) from exc
        if 400 <= status < 500:
            raise HTTPException(status_code=502, detail="Tavily rejected the research request.") from exc
        raise HTTPException(status_code=502, detail="Web research is temporarily unavailable.") from exc
    except (httpx.TimeoutException, httpx.RequestError) as exc:
        raise HTTPException(status_code=502, detail="Tavily could not be reached. Please retry shortly.") from exc
    except ValueError as exc:
        raise HTTPException(status_code=502, detail="Tavily returned an invalid response.") from exc

    results = data.get("results", []) if isinstance(data, dict) else []
    sources = extract_sources(results)
    answer = data.get("answer", "") if isinstance(data, dict) else ""
    if not isinstance(answer, str) or not answer.strip():
        snippets = [
            f"- {item.get('title', item.get('url', 'Source'))}: {item.get('content', '')}"
            for item in results[:8]
            if isinstance(item, dict) and item.get("content")
        ]
        answer = "Tavily returned these relevant web results:\n" + "\n".join(snippets)
    if not answer.strip():
        raise HTTPException(status_code=502, detail="Tavily returned no usable research results.")

    return {
        "answer": answer,
        "model": "Tavily Search",
        "response_id": data.get("request_id") if isinstance(data, dict) else None,
        "effort": "basic",
        "sources": sources,
    }
