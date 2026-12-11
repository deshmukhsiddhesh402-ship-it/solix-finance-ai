"""Stable response models for the finance-agent catalog API."""
from pydantic import BaseModel, Field


class AgentMetadata(BaseModel):
    agent_id: str = Field(min_length=1)
    name: str = Field(min_length=1)
    purpose: str = Field(min_length=1)
    status: str = Field(min_length=1)
    data_access: str = Field(min_length=1)
    allowed_actions: list[str]
    human_approval_required: bool


class AgentCatalogResponse(BaseModel):
    agents: list[AgentMetadata]
    execution_enabled: bool
    message: str = Field(min_length=1)
