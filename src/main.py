"""Starter AI Agent, MCP, and Evaluation module for the conference demo."""


class MCPToolRegistry:
    """Placeholder registry for Model Context Protocol (MCP) tools."""

    def __init__(self):
        self.tools = {}

    def register_tool(self, name: str, handler) -> None:
        self.tools[name] = handler

    def list_tools(self) -> list[str]:
        return list(self.tools.keys())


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
