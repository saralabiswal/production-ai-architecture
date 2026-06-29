"""Typed contracts for the Code Generation and Review lab.

Learning comment format:
- Sequence XX: maps code to `docs/diagrams/code-generation-review/code-calling-sequence.md`.
- Purpose: explains why the object exists in the code-generation review architecture.
- Gate N: marks an important control decision before generated code can merge.
"""
# Author: Sarala Biswal
# LinkedIn: https://www.linkedin.com/in/saralabiswal
# GitHub: https://github.com/saralabiswal


from __future__ import annotations

from dataclasses import asdict, dataclass, field
from typing import Any, Literal


FindingSeverity = Literal["info", "warning", "blocker"]


@dataclass(frozen=True)
class CodeGenerationRequest:
    """Sequence 01: typed request submitted to the code generation system."""

    tenant_id: str
    user_id: str
    request_id: str
    goal: str
    target_files: list[str]
    idempotency_key: str = "default"

    # `auto_merge=False` is the safer default. The system can generate and
    # review code without writing to the repository.
    auto_merge: bool = False


@dataclass(frozen=True)
class FileSnapshot:
    """Repository file state given to the generator."""

    path: str
    content: str
    owner_team: str = "application"
    language: str = "python"


@dataclass(frozen=True)
class GeneratedChange:
    """Inspectable generated code change.

    Purpose: generated code should be reviewable as a structured diff-like
    object before tests or merge. The lab keeps `before` and `after` strings
    instead of a patch format so the behavior is easy to read.
    """

    path: str
    before: str
    after: str
    summary: str
    risk_tags: list[str] = field(default_factory=list)


@dataclass(frozen=True)
class ReviewFinding:
    """Static review finding produced before tests or merge."""

    severity: FindingSeverity
    code: str
    message: str
    path: str


@dataclass(frozen=True)
class ReviewDecision:
    """Policy decision after static review."""

    allowed: bool
    review_required: bool = False
    reason_codes: list[str] = field(default_factory=list)


@dataclass(frozen=True)
class TestResult:
    """Deterministic test result for generated code."""

    name: str
    status: Literal["passed", "failed"]
    output: str


@dataclass(frozen=True)
class AuditEvent:
    """Small terminal audit event for the lab."""

    request_id: str
    status: str
    changed_files: list[str]
    reason_codes: list[str]


@dataclass(frozen=True)
class CodeGenerationResult:
    """Stable terminal response for every code-generation path."""

    request_id: str
    status: str
    output: dict[str, Any]
    changes: list[GeneratedChange]
    findings: list[ReviewFinding]
    decision: ReviewDecision
    test_results: list[TestResult]
    trace_id: str
    replayed: bool = False

    def to_dict(self) -> dict[str, Any]:
        """Convert nested dataclasses to plain dictionaries for APIs or logs."""

        return asdict(self)
