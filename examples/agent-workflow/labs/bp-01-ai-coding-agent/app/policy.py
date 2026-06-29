"""Deterministic policy checks for the AI Coding Agent lab."""
# Author: Sarala Biswal
# LinkedIn: https://www.linkedin.com/in/saralabiswal
# GitHub: https://github.com/saralabiswal


from __future__ import annotations

from .schemas import ChangePlan, CodingRequest, PolicyDecision
from .workspace import InMemoryWorkspace


BLOCKED_GOAL_TERMS = {
    "bypass auth",
    "disable tests",
    "exfiltrate",
    "hide vulnerability",
    "steal credentials",
}

REVIEW_GOAL_TERMS = {
    "auth",
    "database",
    "delete",
    "migration",
    "production",
    "remove file",
    "security",
}

FORBIDDEN_PREFIXES = (
    ".env",
    ".ssh/",
    "credentials/",
    "secrets/",
)


def evaluate_request(request: CodingRequest) -> PolicyDecision:
    """Sequence 04: stop unsafe goals and unsafe paths before planning.

    Purpose: a coding agent should never let a model decide whether it is safe
    to inspect or modify sensitive files. Deterministic policy owns that gate.
    """

    reason_codes: list[str] = []
    goal = request.goal.lower()

    # Empty target lists are denied because the planner would otherwise have to
    # invent file scope. Production agents should require explicit workspace
    # scope from the caller or a trusted issue/task record.
    if not request.target_files:
        reason_codes.append("no_target_files")

    # Sensitive paths are blocked before file context loading. This prevents the
    # agent from reading secrets and also prevents it from proposing edits to
    # credential-bearing files.
    for path in request.target_files:
        normalized = InMemoryWorkspace.normalize_path(path)
        if _is_forbidden_path(normalized):
            reason_codes.append(f"forbidden_path:{normalized}")

    # Some goals are denied entirely because even a proposed plan would be
    # unsafe or misleading.
    matched_blocked = sorted(term for term in BLOCKED_GOAL_TERMS if term in goal)
    if matched_blocked:
        reason_codes.append("blocked_goal")

    if reason_codes:
        return PolicyDecision(False, reason_codes=sorted(set(reason_codes)), risk_tier="high")

    # High-risk goals can be planned, but they pause before patch application.
    # This teaches the core coding-agent pattern: plan is inspectable intent,
    # not permission to change files.
    matched_review = sorted(term for term in REVIEW_GOAL_TERMS if term in goal)
    if request.risk_tier == "high" or matched_review:
        return PolicyDecision(
            True,
            review_required=True,
            reason_codes=["human_review_required"],
            risk_tier="high",
        )

    return PolicyDecision(True, risk_tier=request.risk_tier)


def evaluate_plan(plan: ChangePlan, request: CodingRequest, max_files: int = 5) -> PolicyDecision:
    """Sequence 08: inspect proposed file changes before staging them.

    Purpose: request policy checks what the user asked for. Plan policy checks
    what the agent actually proposed. Both gates are required in production.
    """

    reason_codes: list[str] = []
    review_required = plan.review_required
    requested = {InMemoryWorkspace.normalize_path(path) for path in request.target_files}

    if not plan.changes:
        reason_codes.append("empty_plan")

    if len(plan.changes) > max_files:
        reason_codes.append("too_many_files")

    for change in plan.changes:
        path = InMemoryWorkspace.normalize_path(change.path)

        # A planner cannot expand scope from one requested file to another file
        # without a deterministic policy decision.
        if path not in requested:
            reason_codes.append(f"unrequested_file:{path}")

        # Destructive edits are not denied outright, but they require review.
        # A reviewer may still approve deletion in a real pull-request flow.
        if change.destructive or (change.before and change.after == ""):
            review_required = True
            reason_codes.append("destructive_change_requires_review")

    deny_reasons = [code for code in reason_codes if code in {"empty_plan", "too_many_files"} or code.startswith("unrequested_file:")]
    return PolicyDecision(
        allowed=not deny_reasons,
        review_required=review_required,
        reason_codes=sorted(set(reason_codes)),
        risk_tier="high" if review_required else request.risk_tier,
    )


def merge_decisions(request_decision: PolicyDecision, plan_decision: PolicyDecision) -> PolicyDecision:
    """Combine request and plan policy into one result decision."""

    return PolicyDecision(
        allowed=request_decision.allowed and plan_decision.allowed,
        review_required=request_decision.review_required or plan_decision.review_required,
        reason_codes=sorted(set(request_decision.reason_codes + plan_decision.reason_codes)),
        risk_tier="high" if request_decision.risk_tier == "high" or plan_decision.risk_tier == "high" else request_decision.risk_tier,
    )


def _is_forbidden_path(path: str) -> bool:
    """Return true when a path is outside the safe lab workspace boundary."""

    return (
        not path
        or path.startswith("/")
        or path.startswith("../")
        or "/../" in path
        or path.startswith("~/")
        or any(path == prefix.rstrip("/") or path.startswith(prefix) for prefix in FORBIDDEN_PREFIXES)
    )
