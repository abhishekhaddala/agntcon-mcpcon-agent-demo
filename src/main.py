"""Starter AI Agent, MCP, and Evaluation module for the conference demo."""


class MCPToolRegistry:
    """Placeholder registry for Model Context Protocol (MCP) tools."""

    def __init__(self):
        self.tools = {}

    def register_tool(self, name: str, handler) -> None:
        self.tools[name] = handler

    def list_tools(self) -> list[str]:
        return list(self.tools.keys())"""AI Agent, Model Context Protocol (MCP) tool registry, and evaluation module."""

from dataclasses import dataclass, field
from typing import Any, Callable, Dict, List, Optional


@dataclass
class MCPTool:
    """Represents a Model Context Protocol (MCP) tool definition."""

    name: str
    description: str
    handler: Callable[..., Any]
    input_schema: Dict[str, Any] = field(
        default_factory=lambda: {
            "type": "object",
            "properties": {"query": {"type": "string"}},
            "required": ["query"],
        }
    )

    def to_mcp_schema(self) -> Dict[str, Any]:
        """Return the tool metadata in MCP tools/list format."""
        return {
            "name": self.name,
            "description": self.description,
            "inputSchema": self.input_schema,
        }


class MCPToolRegistry:
    """Registry and dispatcher for Model Context Protocol (MCP) tools."""

    def __init__(self) -> None:
        self.tools: Dict[str, MCPTool] = {}

    def register_tool(
        self,
        name: str,
        handler: Callable[..., Any],
        description: str = "",
        input_schema: Optional[Dict[str, Any]] = None,
    ) -> None:
        """Register an MCP tool handler with optional description and JSON schema."""
        if not name or not callable(handler):
            raise ValueError("Tool name must be non-empty and handler must be callable.")
        schema = input_schema or {
            "type": "object",
            "properties": {"query": {"type": "string"}},
            "required": ["query"],
        }
        self.tools[name] = MCPTool(
            name=name,
            description=description or f"Execute {name} tool",
            handler=handler,
            input_schema=schema,
        )

    def list_tools(self) -> List[str]:
        """Return registered MCP tool names."""
        return list(self.tools.keys())

    def list_tool_schemas(self) -> List[Dict[str, Any]]:
        """Return MCP-compliant tool descriptors for discovery (tools/list)."""
        return [tool.to_mcp_schema() for tool in self.tools.values()]

    def call_tool(
        self, name: str, arguments: Optional[Dict[str, Any]] = None
    ) -> Dict[str, Any]:
        """Invoke a registered MCP tool and return an MCP tools/call response."""
        tool = self.tools.get(name)
        if tool is None:
            return {
                "content": [{"type": "text", "text": f"Unknown MCP tool: {name}"}],
                "isError": True,
            }

        args = arguments or {}
        try:
            result = tool.handler(**args) if args else tool.handler()
            text_output = result if isinstance(result, str) else str(result)
            return {
                "content": [{"type": "text", "text": text_output}],
                "structuredContent": result,
                "isError": False,
            }
        except Exception as exc:
            return {
                "content": [{"type": "text", "text": f"Tool execution error: {exc}"}],
                "isError": True,
            }


_SESSIONS = [
    {
        "title": "Opening Keynote: Autonomous Agents & MCP",
        "topic": "keynote",
        "time": "09:00 AM",
        "room": "Main Hall A",
    },
    {
        "title": "Building Reliable MCP Tool Servers",
        "topic": "mcp",
        "time": "11:00 AM",
        "room": "Room 204",
    },
    {
        "title": "Evaluating AI Agents with Pytest",
        "topic": "evaluation",
        "time": "02:00 PM",
        "room": "Lab 101",
    },
]

_SPEAKERS = {
    "ada": "Ada Lovelace - Keynote on Agentic Architectures",
    "grace": "Grace Hopper - Standardized Tool Protocols with MCP",
    "alan": "Alan Turing - Deterministic & LLM-based Evaluation",
}

_VENUES = {
    "main": "Main Hall A (Ground Floor) - Keynotes and plenary sessions",
    "mcp": "Room 204 (2nd Floor) - MCP deep-dive workshops",
    "eval": "Lab 101 (1st Floor) - Hands-on testing and evaluation",
}


def _session_lookup(query: str = "") -> str:
    q = query.lower()
    matches = [
        f"{s['title']} at {s['time']} in {s['room']}"
        for s in _SESSIONS
        if not q or s["topic"] in q or any(word in s["title"].lower() for word in q.split())
    ]
    if not matches:
        matches = [f"{s['title']} at {s['time']} in {s['room']}" for s in _SESSIONS]
    return "; ".join(matches)


def _speaker_lookup(query: str = "") -> str:
    q = query.lower()
    matches = [info for key, info in _SPEAKERS.items() if key in q or q in info.lower()]
    if not matches:
        matches = list(_SPEAKERS.values())
    return "; ".join(matches)


def _venue_info(query: str = "") -> str:
    q = query.lower()
    for key, info in _VENUES.items():
        if key in q:
            return info
    return " | ".join(_VENUES.values())


def register_default_tools(registry: MCPToolRegistry) -> None:
    """Register built-in conference MCP tools onto a registry."""
    registry.register_tool(
        name="session_lookup",
        handler=_session_lookup,
        description="Look up AgentCon / MCPCon sessions, keynotes, and schedules.",
    )
    registry.register_tool(
        name="speaker_lookup",
        handler=_speaker_lookup,
        description="Look up conference speakers and their talk topics.",
    )
    registry.register_tool(
        name="venue_info",
        handler=_venue_info,
        description="Get room, floor, and venue directions for conference tracks.",
    )


class ConferenceAgent:
    """AI agent that discovers and orchestrates MCP tools for conference queries."""

    def __init__(
        self,
        name: str = "conference-demo-agent",
        registry: Optional[MCPToolRegistry] = None,
        auto_register_defaults: bool = True,
    ) -> None:
        self.name = name
        self.registry = registry if registry is not None else MCPToolRegistry()
        if auto_register_defaults and not self.registry.list_tools():
            register_default_tools(self.registry)

    def plan_tool_call(self, query: str) -> Optional[Dict[str, Any]]:
        """Select the best matching MCP tool and arguments for a user query."""
        q = query.lower().strip()
        if not q:
            return None

        available = self.registry.list_tools()
        if any(kw in q for kw in ("speaker", "who", "ada", "grace", "alan")) and "speaker_lookup" in available:
            return {"name": "speaker_lookup", "arguments": {"query": query}}
        if any(kw in q for kw in ("room", "venue", "where", "floor", "hall")) and "venue_info" in available:
            return {"name": "venue_info", "arguments": {"query": query}}
        if any(kw in q for kw in ("session", "keynote", "schedule", "talk", "mcp", "eval")) and "session_lookup" in available:
            return {"name": "session_lookup", "arguments": {"query": query}}

        for tool_name in available:
            if tool_name.lower() in q:
                return {"name": tool_name, "arguments": {"query": query}}

        if available:
            return {"name": available[0], "arguments": {"query": query}}
        return None

    def run(self, query: str) -> Dict[str, Any]:
        """Execute the MCP discovery -> plan -> tool call -> response loop."""
        available_tools = self.registry.list_tools()
        if not query or not query.strip():
            return {
                "agent": self.name,
                "query": query,
                "available_tools": available_tools,
                "selected_tool": None,
                "tool_result": None,
                "status": "error",
                "response": "Query must be a non-empty string.",
            }

        plan = self.plan_tool_call(query)
        if plan is None:
            return {
                "agent": self.name,
                "query": query,
                "available_tools": available_tools,
                "selected_tool": None,
                "tool_result": None,
                "status": "ok",
                "response": f"Processed query without tools: {query}",
            }

        tool_result = self.registry.call_tool(plan["name"], plan["arguments"])
        content_items = tool_result.get("content", [])
        tool_text = content_items[0].get("text", "") if content_items else ""
        status = "error" if tool_result.get("isError") else "ok"

        return {
            "agent": self.name,
            "query": query,
            "available_tools": available_tools,
            "selected_tool": plan["name"],
            "tool_result": tool_result,
            "status": status,
            "response": f"[{plan['name']}] {tool_text}".strip(),
        }


@dataclass
class EvaluationCase:
    """Structured evaluation case for testing agent routing and response quality."""

    query: str
    expected_tool: Optional[str] = None
    expected_keywords: List[str] = field(default_factory=list)


def evaluate_agent(agent: ConferenceAgent, test_cases: List[Any]) -> Dict[str, Any]:
    """Evaluate a ConferenceAgent against string queries or EvaluationCase objects."""
    results: List[Dict[str, Any]] = []
    for case in test_cases:
        if isinstance(case, str):
            query = case
            expected_tool = None
            expected_keywords: List[str] = []
        elif isinstance(case, EvaluationCase):
            query = case.query
            expected_tool = case.expected_tool
            expected_keywords = case.expected_keywords
        elif isinstance(case, dict):
            query = str(case.get("query", ""))
            expected_tool = case.get("expected_tool")
            expected_keywords = list(case.get("expected_keywords", []))
        else:
            raise TypeError(f"Unsupported test case type: {type(case).__name__}")

        output = agent.run(query)
        response_text = str(output.get("response", ""))
        tool_ok = expected_tool is None or output.get("selected_tool") == expected_tool
        keywords_ok = all(kw.lower() in response_text.lower() for kw in expected_keywords)
        passed = output.get("status") == "ok" and bool(response_text) and tool_ok and keywords_ok

        results.append(
            {
                "query": query,
                "selected_tool": output.get("selected_tool"),
                "passed": passed,
                "output": output,
            }
        )

    total = len(results)
    passed_count = sum(1 for item in results if item["passed"])
    return {
        "total": total,
        "passed": passed_count,
        "failed": total - passed_count,
        "pass_rate": (passed_count / total) if total else 0.0,
        "results": results,
    }



class ConferenceAgent:
    """Starter AI agent for the AgentCon / MCPCon application."""

    def __init__(self, name: str = "conference-demo-agent"):
        self.name = name
        self.registry = MCPToolRegistry()

    def run(self, query: str) -> dict:
        return {
            "agent": self.name,
            "query": query,
            "available_tools": self.registry.list_tools(),
            "response": f"Processed query: {query}",
        }


def evaluate_agent(agent: ConferenceAgent, test_cases: list[str]) -> dict:
    """Basic evaluation harness for the conference agent."""
    results = [agent.run(case) for case in test_cases]
    return {"total": len(results), "passed": len(results), "results": results}


if __name__ == "__main__":
    agent = ConferenceAgent()
    agent.registry.register_tool("session_lookup", lambda q: f"Session info for {q}")
    summary = evaluate_agent(agent, ["Keynote schedule", "MCP workshop"])
    print(summary)
