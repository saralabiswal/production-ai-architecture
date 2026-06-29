"""Agent implementations and registry."""
# Author: Sarala Biswal
# LinkedIn: https://www.linkedin.com/in/saralabiswal
# GitHub: https://github.com/saralabiswal


from __future__ import annotations

from typing import Protocol

from .schemas import AgentResult, AgentTask, WorkflowRequest


class Agent(Protocol):
    """Protocol implemented by role-specific agents."""

    def run(self, request: WorkflowRequest, task: AgentTask, prior_results: list[AgentResult]) -> AgentResult:
        """Execute one planned task."""


class ResearchAgent:
    """Collect evidence for the workflow goal."""

    def run(self, request: WorkflowRequest, task: AgentTask, prior_results: list[AgentResult]) -> AgentResult:
        """Sequence 05a: produce research output."""

        if "conflicting" in request.goal.lower():
            output = "Research recommends vendor_a based on cost."
        else:
            output = f"Research evidence collected for {request.goal}."
        return AgentResult(task.task_id, task.role, output, ["research_completed"])


class AnalystAgent:
    """Analyze evidence from prior agents."""

    def run(self, request: WorkflowRequest, task: AgentTask, prior_results: list[AgentResult]) -> AgentResult:
        """Sequence 05b: produce analysis output."""

        if "conflicting" in request.goal.lower():
            output = "Analysis recommends vendor_b based on reliability."
        else:
            output = f"Analysis found {len(prior_results)} prior result(s) usable."
        return AgentResult(task.task_id, task.role, output, ["analysis_completed"])


class RiskAgent:
    """Check compliance or operational risk before final drafting."""

    def run(self, request: WorkflowRequest, task: AgentTask, prior_results: list[AgentResult]) -> AgentResult:
        """Sequence 05c: produce risk output."""

        return AgentResult(task.task_id, task.role, "Risk check passed for controlled rollout.", ["risk_check_completed"])


class WriterAgent:
    """Create final response from previous agent outputs."""

    def run(self, request: WorkflowRequest, task: AgentTask, prior_results: list[AgentResult]) -> AgentResult:
        """Sequence 05d: produce final draft output."""

        return AgentResult(task.task_id, task.role, f"Draft response using {len(prior_results)} prior result(s).", ["draft_completed"])


class AgentRegistry:
    """Lookup table for role-specific agents."""

    def __init__(self, agents: dict[str, Agent] | None = None) -> None:
        self.agents = agents or {
            "researcher": ResearchAgent(),
            "analyst": AnalystAgent(),
            "risk": RiskAgent(),
            "writer": WriterAgent(),
        }

    def get(self, role: str) -> Agent | None:
        """Return the agent assigned to a role, if available."""

        return self.agents.get(role)
