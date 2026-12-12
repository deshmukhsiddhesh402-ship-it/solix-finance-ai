"""Finance-agent registry: explicit capabilities and safe rollout metadata.

This registry is intentionally descriptive only. It does not grant data access,
execute tools, post entries, or make compliance decisions. Each agent's future
executor must enforce tenant authorization and deterministic validation itself.
"""
from dataclasses import asdict, dataclass


@dataclass(frozen=True)
class FinanceAgent:
    agent_id: str
    name: str
    purpose: str
    status: str
    data_access: str
    allowed_actions: tuple[str, ...]
    human_approval_required: bool


AGENTS: tuple[FinanceAgent, ...] = (
    FinanceAgent(
        agent_id="finance_copilot",
        name="Finance Copilot",
        purpose="Answer finance questions grounded in verified organization records and deterministic calculations.",
        status="available",
        data_access="organization-scoped read-only ledger and reporting data",
        allowed_actions=("read_reports", "explain_calculations"),
        human_approval_required=True,
    ),
    FinanceAgent(
        agent_id="invoice_accounting",
        name="Invoice & Accounting Agent",
        purpose="Extract invoice fields, flag data-quality issues, and prepare draft accounting classifications.",
        status="planned",
        data_access="approved invoice uploads and organization accounting metadata",
        allowed_actions=("extract_invoice", "suggest_account", "prepare_draft_entry"),
        human_approval_required=True,
    ),
    FinanceAgent(
        agent_id="bank_reconciliation",
        name="Bank Reconciliation Agent",
        purpose="Suggest bank-to-book matches and surface unmatched or suspicious transaction candidates.",
        status="planned",
        data_access="organization-scoped bank statement and posted ledger records",
        allowed_actions=("suggest_matches", "report_exceptions"),
        human_approval_required=True,
    ),
    FinanceAgent(
        agent_id="gst_compliance",
        name="GST & TDS Review Agent",
        purpose="Check tax data for inconsistencies and prepare review summaries; never file returns.",
        status="planned",
        data_access="organization-scoped tax and accounting records",
        allowed_actions=("validate_tax_inputs", "prepare_review_summary"),
        human_approval_required=True,
    ),
    FinanceAgent(
        agent_id="financial_analyst",
        name="Financial Analyst Agent",
        purpose="Explain trends and prepare forecasts using documented deterministic finance methods.",
        status="planned",
        data_access="organization-scoped verified financial statements and reports",
        allowed_actions=("analyze_variance", "prepare_forecast"),
        human_approval_required=True,
    ),
)


def list_agents() -> list[dict]:
    """Return stable, JSON-friendly agent metadata without exposing tenant data."""
    return [
        {
            **asdict(agent),
            "allowed_actions": list(agent.allowed_actions),
        }
        for agent in AGENTS
    ]


def get_agent(agent_id: str) -> FinanceAgent | None:
    """Resolve only registered agent IDs; unknown IDs fail closed."""
    if not isinstance(agent_id, str):
        return None
    return next((agent for agent in AGENTS if agent.agent_id == agent_id), None)
