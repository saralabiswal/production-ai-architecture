"""Plan construction for a multi-agent workflow."""
# Author: Sarala Biswal
# LinkedIn: https://www.linkedin.com/in/saralabiswal
# GitHub: https://github.com/saralabiswal


from __future__ import annotations

from .schemas import AgentTask, WorkflowPlan, WorkflowRequest


class MultiAgentPlanner:
    """Create a dependency-aware plan from a user goal."""

    def plan(self, request: WorkflowRequest) -> WorkflowPlan:
        """Sequence 03: build role-specific tasks."""

        # The lab keeps planning deterministic. The important idea is not the
        # planner's intelligence; it is that a multi-agent workflow needs an
        # explicit task graph so work can be scheduled and audited.
        tasks = [
            AgentTask("research", "researcher", f"Research evidence for: {request.goal}", []),
            AgentTask("analysis", "analyst", "Analyze the research output.", ["research"]),
        ]

        if "compliance" in request.goal.lower():
            tasks.append(AgentTask("risk", "risk", "Check compliance risk before drafting.", ["analysis"]))
            draft_dependencies = ["risk"]
        else:
            draft_dependencies = ["analysis"]

        tasks.append(AgentTask("draft", "writer", "Draft final workflow response.", draft_dependencies))
        return WorkflowPlan(plan_id=f"plan_{request.request_id}", tasks=tasks)
