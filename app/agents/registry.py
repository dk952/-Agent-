"""Agent registry — wires all agents to the orchestrator."""

from app.core.orchestrator import register_agent
from app.agents import (
    researcher,
    content,
    data_analyzer,
    monitor,
    notifier,
    quality_checker,
    decision,
    memory_agent,
)


def register_all():
    """Register all agents with the orchestrator."""
    register_agent("researcher", researcher.run)
    register_agent("content", content.run)
    register_agent("data_analyzer", data_analyzer.run)
    register_agent("monitor", monitor.run)
    register_agent("notifier", notifier.run)
    register_agent("quality_checker", quality_checker.run)
    register_agent("decision", decision.run)
    register_agent("memory_agent", memory_agent.run)
