import asyncio
from fastapi import Response


def test_security_middleware_adds_request_id_header():
    from app.main import security_headers

    async def call_next(_request):
        return Response(content="ok")

    response = asyncio.run(security_headers(object(), call_next))
    request_id = response.headers.get("X-Request-ID")

    assert request_id
    assert len(request_id) == 36
    assert request_id.count("-") == 4
