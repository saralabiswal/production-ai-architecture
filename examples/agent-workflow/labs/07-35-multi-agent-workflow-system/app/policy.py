"""Policy gates for multi-agent workflows."""
# Author: Sarala Biswal
# LinkedIn: https://www.linkedin.com/in/saralabiswal
# GitHub: https://github.com/saralabiswal


from __future__ import annotations

from .schemas import AgentResult, WorkflowRequest


class WorkflowPolicy:
    """Apply request and result-level controls."""

    def evaluate_request(self, request: WorkflowRequest) -> tuple[bool, list[str]]:
        """Sequence 02: stop goals that should never be delegated to agents."""

        goal = request.goal.lower()
        if "delete production" in goal or "bypass approval" in goal:
            return False, ["unsafe_goal_denied"]
        return True, ["request_policy_passed"]

    def evaluate_results(self, results: list[AgentResult]) -> tuple[str, list[str]]:
        """Sequence 07: detect conflicts across agent outputs."""

        outputs = " ".join(result.output.lower() for result in results)

        # Multi-agent workflows can fail even when every individual agent
        # succeeded. Here, two agents produced incompatible vendor choices, so
        # the orchestrator routes the workflow to review instead of pretending
        # consensus exists.
        if "vendor_a" in outputs and "vendor_b" in outputs:
            return "needs_review", ["agent_conflict_detected"]

        return "completed", ["agent_outputs_consistent"]
