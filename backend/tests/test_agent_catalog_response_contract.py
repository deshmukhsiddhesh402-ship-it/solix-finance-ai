from app.schemas.agents import AgentCatalogResponse, AgentMetadata


def test_agent_catalog_response_validates_and_serializes_metadata():
    response = AgentCatalogResponse(
        agents=[
            AgentMetadata(
                agent_id="finance_copilot",
                name="Finance Copilot",
                purpose="Read-only finance explanations",
                status="available",
                data_access="organization-scoped read-only reports",
                allowed_actions=["read_reports"],
                human_approval_required=True,
            )
        ],
        execution_enabled=False,
        message="Agent catalog only.",
    )

    payload = response.model_dump()
    assert payload["execution_enabled"] is False
    assert payload["agents"][0]["allowed_actions"] == ["read_reports"]


def test_agent_catalog_response_rejects_empty_required_strings():
    try:
        AgentMetadata(
            agent_id="",
            name="Finance Copilot",
            purpose="Read-only finance explanations",
            status="available",
            data_access="organization-scoped read-only reports",
            allowed_actions=["read_reports"],
            human_approval_required=True,
        )
    except ValueError:
        return
    raise AssertionError("empty agent_id must be rejected")
