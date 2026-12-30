"""Web-grounded external research endpoint for the Finance Copilot."""
from fastapi import APIRouter, Depends, Query
from pydantic import BaseModel, Field, field_validator

from app.routers.enterprise import require_permission
from app.services.perplexity_service import run_web_research

router = APIRouter()


class ResearchTurn(BaseModel):
    role: str = Field(pattern="^(user|assistant)$")
    content: str = Field(min_length=1, max_length=4000)


class ResearchRequest(BaseModel):
    question: str = Field(min_length=1, max_length=4000)
    effort: str = Field(default="low", pattern="^(fast|low|medium|high|xhigh|ultra)$")
    model: str | None = Field(default=None, min_length=1, max_length=160)
    history: list[ResearchTurn] = Field(default_factory=list, max_length=12)

    @field_validator("question")
    @classmethod
    def question_not_blank(cls, value: str) -> str:
        if not value.strip():
            raise ValueError("Question cannot be blank.")
        return value.strip()


@router.post("/research")
def research_copilot(
    req: ResearchRequest,
    org_id: str = Query(...),
    _user: str = Depends(require_permission("reports", "view")),
):
    # The organization permission check is retained for parity with the
    # existing copilot. No private ledger rows are sent to Perplexity.
    return run_web_research(
        question=req.question,
        effort=req.effort,
        model=req.model,
        history=[turn.model_dump() for turn in req.history],
    )
