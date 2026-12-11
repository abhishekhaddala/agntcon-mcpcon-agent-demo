"""Pytest suite for the conference AI agent, MCP tool registry, and evaluation logic."""

import pytest

from src.main import (
    ConferenceAgent,
    EvaluationCase,
    MCPToolRegistry,
    evaluate_agent,
)


def test_mcp_tool_registration_and_call():
    registry = MCPToolRegistry()
    registry.register_tool(
        name="custom_echo",
        handler=lambda query: f"Echo: {query}",
        description="Echoes a query back to the caller.",
    )

    assert "custom_echo" in registry.list_tools()
    schemas = registry.list_tool_schemas()
    assert len(schemas) == 1
    assert schemas[0]["name"] == "custom_echo"
    assert "inputSchema" in schemas[0]

    ok_result = registry.call_tool("custom_echo", {"query": "hello mcp"})
    assert ok_result["isError"] is False
    assert ok_result["content"][0]["text"] == "Echo: hello mcp"

    err_result = registry.call_tool("missing_tool", {"query": "hello"})
    assert err_result["isError"] is True


def test_agent_mcp_routing_and_orchestration():
    agent = ConferenceAgent()
    assert set(agent.registry.list_tools()) >= {
        "session_lookup",
        "speaker_lookup",
        "venue_info",
    }

    speaker_out = agent.run("Who is the speaker Ada?")
    assert speaker_out["status"] == "ok"
    assert speaker_out["selected_tool"] == "speaker_lookup"
    assert "Ada Lovelace" in speaker_out["response"]

    venue_out = agent.run("Where is the MCP workshop room?")
    assert venue_out["status"] == "ok"
    assert venue_out["selected_tool"] == "venue_info"
    assert "Room 204" in venue_out["response"]

    session_out = agent.run("Show me the keynote schedule")
    assert session_out["status"] == "ok"
    assert session_out["selected_tool"] == "session_lookup"
    assert "Main Hall A" in session_out["response"]


def test_agent_rejects_empty_query():
    agent = ConferenceAgent()
    result = agent.run("   ")
    assert result["status"] == "error"
    assert result["selected_tool"] is None


def test_agent_evaluation_with_cases():
    agent = ConferenceAgent()
    cases = [
        EvaluationCase(
            query="Keynote schedule",
            expected_tool="session_lookup",
            expected_keywords=["Keynote", "09:00 AM"],
        ),
        EvaluationCase(
            query="Who is Grace Hopper?",
            expected_tool="speaker_lookup",
            expected_keywords=["Grace Hopper", "MCP"],
        ),
        EvaluationCase(
            query="Where is the eval lab?",
            expected_tool="venue_info",
            expected_keywords=["Lab 101"],
        ),
    ]
    summary = evaluate_agent(agent, cases)
    assert summary["total"] == 3
    assert summary["passed"] == 3
    assert summary["failed"] == 0
    assert summary["pass_rate"] == pytest.approx(1.0)


def test_agent_evaluation_detects_mismatch():
    agent = ConferenceAgent()
    cases = [
        EvaluationCase(
            query="Keynote schedule",
            expected_tool="venue_info",
            expected_keywords=["Keynote"],
        )
    ]
    summary = evaluate_agent(agent, cases)
    assert summary["total"] == 1
    assert summary["passed"] == 0
    assert summary["failed"] == 1
