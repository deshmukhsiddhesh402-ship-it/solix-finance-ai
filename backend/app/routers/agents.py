"""Solix Finance Agent catalog API.

The catalog endpoint is permission-gated and exposes metadata only. It is not
an agent execution endpoint; future execution routes must validate tenant
membership, role, input schemas, tool allowlists, and approval state.
"""
from fastapi import APIRouter, Depends
from app.routers.enterprise import require_permission
from app.services.agent_registry import list_agents
from app.schemas.agents import AgentCatalogResponse

router = APIRouter()


@router.get("/catalog", response_model=AgentCatalogResponse)
def agent_catalog(
    _user: str = Depends(require_permission("reports", "view")),
):
    return {
        "agents": list_agents(),
        "execution_enabled": False,
        "message": "Agent catalog only. Planned agents are not yet executable.",
    }
