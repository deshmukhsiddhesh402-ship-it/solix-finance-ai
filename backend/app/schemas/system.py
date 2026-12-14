"""Stable response contracts for operational health probes."""
from pydantic import BaseModel, ConfigDict


class HealthResponse(BaseModel):
    model_config = ConfigDict(extra="forbid")

    status: str
    service: str


class ReadinessResponse(HealthResponse):
    database: str
