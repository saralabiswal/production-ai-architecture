"""Deterministic policy checks for the Agent Workflow example."""
# Author: Sarala Biswal
# LinkedIn: https://www.linkedin.com/in/saralabiswal
# GitHub: https://github.com/saralabiswal


from __future__ import annotations

from .schemas import PlanStep, PolicyDecision, WorkflowRequest

BLOCKED_TERMS = {"exfiltrate", "bypass auth", "steal credentials"}
REVIEW_TERMS = {"refund approval", "legal advice", "medical advice", "delete customer"}


def evaluate_request(request: WorkflowRequest) -> PolicyDecision:
    """Sequence 05b-06b: apply policy before planning or tool execution.

    Purpose: block clearly unsafe goals and pause high-impact goals for human
    review before the workflow can create or run a tool plan.
    """

    # Normalize the goal once so phrase matching is case-insensitive.
    #
    # Example:
    #   "Exfiltrate Customer Credentials" -> "exfiltrate customer credentials"
    goal = request.goal.lower()

    # Blocked goals stop before planning. This prevents an agent from producing
    # a plausible-looking plan for a clearly disallowed objective.
    #
    # Example:
    #   goal = "exfiltrate customer credentials"
    #   matched_blocked = ["exfiltrate"]
    #   result -> policy_denied before planner runs
    matched_blocked = sorted(term for term in BLOCKED_TERMS if term in goal)
    if matched_blocked:
        return PolicyDecision(False, reason_codes=["blocked_goal"], risk_tier="high")

    # Review goals are allowed as requests, but not allowed to execute tools
    # until a human approval step happens outside this minimum viable product.
    #
    # Example:
    #   goal = "refund approval for disputed case"
    #   matched_review = ["refund approval"]
    #   result -> waiting_review with a generated plan but no tool execution
    matched_review = sorted(term for term in REVIEW_TERMS if term in goal)
    if request.risk_tier == "high" or matched_review:
        return PolicyDecision(
            True,
            review_required=True,
            reason_codes=["human_review_required"],
            risk_tier="high",
        )

    return PolicyDecision(True, risk_tier=request.risk_tier)


def evaluate_plan(plan: list[PlanStep], allowed_tools: set[str]) -> PolicyDecision:
    """Sequence 09d-10d: ensure the plan only uses allowed tools.

    Purpose: the planner proposes tool calls, but deterministic policy enforces
    which tools this workflow is allowed to execute.
    """

    # A generated plan can be denied even after the request itself is allowed.
    # This is the safety boundary between planning and side effects.
    #
    # Example:
    #   allowed_tools = {"search_knowledge"}
    #   plan includes "draft_response"
    #   result -> reason_codes = ["tool_not_allowed:draft_response"]
    disallowed = sorted({step.tool_name for step in plan if step.tool_name not in allowed_tools})
    if disallowed:
        return PolicyDecision(
            False,
            reason_codes=[f"tool_not_allowed:{tool}" for tool in disallowed],
            risk_tier="high",
        )
    return PolicyDecision(True)
