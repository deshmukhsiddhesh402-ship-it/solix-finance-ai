from app.services.agent_registry import AGENTS, get_agent, list_agents


def test_agent_ids_are_unique_and_stable():
    ids = [agent.agent_id for agent in AGENTS]
    assert len(ids) == len(set(ids))
    assert "finance_copilot" in ids
    assert "bank_reconciliation" in ids


def test_catalog_is_json_friendly_and_marks_future_agents():
    catalog = list_agents()
    assert catalog
    assert all(isinstance(agent["allowed_actions"], list) for agent in catalog)
    assert all(agent["human_approval_required"] is True for agent in catalog)
    assert next(agent for agent in catalog if agent["agent_id"] == "finance_copilot")["status"] == "available"
    assert next(agent for agent in catalog if agent["agent_id"] == "gst_compliance")["status"] == "planned"


def test_unknown_agent_fails_closed():
    assert get_agent("not-a-solix-agent") is None
    assert get_agent(None) is None


def test_registry_does_not_claim_execution_for_planned_agents():
    planned = [agent for agent in AGENTS if agent.status == "planned"]
    assert planned
    assert all(agent.allowed_actions for agent in planned)
    assert all(agent.human_approval_required for agent in planned)
