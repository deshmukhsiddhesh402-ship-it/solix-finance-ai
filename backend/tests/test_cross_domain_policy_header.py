import asyncio
from fastapi import Response


def test_security_middleware_adds_cross_domain_policy_header():
    from app.main import security_headers

    async def call_next(_request):
        return Response(content="ok")

    response = asyncio.run(security_headers(object(), call_next))

    assert response.headers["X-Permitted-Cross-Domain-Policies"] == "none"
