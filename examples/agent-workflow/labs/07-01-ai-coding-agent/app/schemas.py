"""Typed contracts for the AI Coding Agent learning lab.

Learning comment format:
- Sequence XX: maps code to `docs/diagrams/ai-coding-agent/code-calling-sequence.md`.
- Gate N: marks a deterministic control point before file changes are committed.
- Purpose: explains why each object exists in a production coding-agent architecture.
"""
# Author: Sarala Biswal
# LinkedIn: https://www.linkedin.com/in/saralabiswal
# GitHub: https://github.com/saralabiswal


from __future__ import annotations

from dataclasses import asdict, dataclass, field
from typing import Any


@dataclass(frozen=True)
class CodingRequest:
    """Sequence 01: typed request submitted to the coding agent.

    Purpose: carry the user goal, tenant/user boundary, requested files,
    idempotency key, risk tier, and apply mode through the workflow as explicit
    data instead of loose dictionaries.
    """

    tenant_id: str
    user_id: str
    request_id: str
    goal: str
    target_files: list[str]
    idempotency_key: str | None = None
    risk_tier: str = "standard"
    auto_apply: bool = False
    metadata: dict[str, str] = field(default_factory=dict)


@dataclass(frozen=True)
class FileContext:
    """One file snapshot loaded before planning.

    Purpose: planning should use an explicit, auditable view of file state. In
    production this could come from Git, a remote workspace, or a sandbox.
    """

    path: str
    content: str
    exists: bool


@dataclass(frozen=True)
class FileChange:
    """One proposed file change.

    Purpose: separate proposed change data from the act of applying it. This is
    the boundary where policy, review, diff display, and tests can inspect the
    agent's intent before the workspace changes.
    """

    path: str
    before: str
    after: str
    summary: str
    destructive: bool = False


@dataclass(frozen=True)
class ChangePlan:
    """Inspectable coding-agent plan produced before applying a patch."""

    goal_summary: str
    changes: list[FileChange]
    test_commands: list[str]
    review_required: bool = False
    reason_codes: list[str] = field(default_factory=list)


@dataclass(frozen=True)
class PolicyDecision:
    """Allow, deny, or review decision with stable reason codes."""

    allowed: bool
    review_required: bool = False
    reason_codes: list[str] = field(default_factory=list)
    risk_tier: str = "standard"


@dataclass(frozen=True)
class TestResult:
    """Result from deterministic checks against a staged workspace."""

    command: str
    status: str
    output: str


@dataclass(frozen=True)
class Checkpoint:
    """Small progress record used to explain the workflow path."""

    checkpoint_id: str
    status: str
    detail: str


@dataclass(frozen=True)
class CodingResult:
    """Stable terminal response for every coding-agent path.

    Purpose: callers always receive the same shape whether the request is
    completed, denied, waiting for review, only proposed, failed tests, or
    replayed by idempotency.
    """

    request_id: str
    run_id: str
    status: str
    output: dict[str, Any]
    policy_decision: PolicyDecision
    plan: ChangePlan | None
    test_results: list[TestResult]
    checkpoints: list[Checkpoint]
    trace_id: str
    replayed: bool = False

    def to_dict(self) -> dict[str, Any]:
        """Convert nested dataclasses into plain dictionaries for display."""

        return asdict(self)
