"""Typed contracts for the Agent Workflow learning example.

Purpose: these dataclasses make the agent workflow inspectable. Planning,
policy, tools, checkpoints, and results all exchange explicit objects instead
of loose dictionaries.
"""
# Author: Sarala Biswal
# LinkedIn: https://www.linkedin.com/in/saralabiswal
# GitHub: https://github.com/saralabiswal


from __future__ import annotations

from dataclasses import asdict, dataclass, field
from typing import Any


@dataclass(frozen=True)
class WorkflowRequest:
    """Sequence 01: typed workflow request submitted by a caller or test.

    Purpose: carry the tenant/user boundary, the user goal, an optional
    idempotency key, and risk metadata into the workflow service.
    """

    tenant_id: str
    user_id: str
    request_id: str
    goal: str
    idempotency_key: str | None = None
    risk_tier: str = "standard"
    metadata: dict[str, str] = field(default_factory=dict)


@dataclass(frozen=True)
class PlanStep:
    """One planned tool call before execution.

    Purpose: make agent intent inspectable before side effects happen.
    """

    step_id: str
    tool_name: str
    purpose: str
    input: dict[str, Any]


@dataclass(frozen=True)
class PolicyDecision:
    """Request or plan policy decision used by the workflow service."""

    allowed: bool
    review_required: bool = False
    reason_codes: list[str] = field(default_factory=list)
    risk_tier: str = "standard"


@dataclass(frozen=True)
class ToolResult:
    """Result returned after an approved tool step executes."""

    step_id: str
    tool_name: str
    status: str
    output: dict[str, Any]


@dataclass(frozen=True)
class Checkpoint:
    """Small progress record for workflow state and learning visibility."""

    checkpoint_id: str
    status: str
    detail: str


@dataclass(frozen=True)
class WorkflowResult:
    """Stable terminal response for completed, denied, review, or replay paths."""

    request_id: str
    run_id: str
    status: str
    output: dict[str, Any]
    policy_decision: PolicyDecision
    plan: list[PlanStep]
    tool_results: list[ToolResult]
    checkpoints: list[Checkpoint]
    trace_id: str
    replayed: bool = False

    def to_dict(self) -> dict[str, Any]:
        """Convert the result and nested dataclasses into plain dictionaries."""

        return asdict(self)
