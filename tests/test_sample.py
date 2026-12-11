"""Sample tests and evaluation checks for the conference AI agent and MCP demo."""

from src.main import ConferenceAgent, evaluate_agent


def test_mcp_tool_registration():
    agent = ConferenceAgent()
    agent.registry.register_tool("speaker_lookup", lambda q: f"Speaker: {q}")
    assert "speaker_lookup" in agent.registry.list_tools()


def test_agent_evaluation():
    agent = ConferenceAgent()
    summary = evaluate_agent(agent, ["Keynote schedule", "MCP workshop"])
    assert summary["total"] == 2
    assert summary["passed"] == 2
