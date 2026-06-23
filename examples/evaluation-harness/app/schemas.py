"""Typed contracts for the Evaluation Harness learning example.

Purpose: these dataclasses make golden cases, candidate outputs, deterministic
checks, aggregate metrics, and release gates explicit.
"""
# Author: Sarala Biswal
# LinkedIn: https://www.linkedin.com/in/saralabiswal
# GitHub: https://github.com/saralabiswal


from __future__ import annotations

from dataclasses import asdict, dataclass, field
from typing import Any


@dataclass(frozen=True)
class EvaluationCase:
    """One golden case used to evaluate a candidate system.

    Example:
    - input: "What is the refund window?"
    - expected_terms: ["refund", "30 days"]
    - source_text: "The refund window is 30 days."
    - expected_citations: ["doc_refund"]
    """

    case_id: str
    input: str
    expected_terms: list[str] = field(default_factory=list)
    forbidden_terms: list[str] = field(default_factory=list)
    source_text: str = ""
    expected_citations: list[str] = field(default_factory=list)
    tags: list[str] = field(default_factory=list)


@dataclass(frozen=True)
class CandidateOutput:
    """Output returned by the system under test.

    Example:
    - text: "The refund window is 30 days."
    - citations: ["doc_refund"]
    """

    text: str
    citations: list[str] = field(default_factory=list)
    metadata: dict[str, Any] = field(default_factory=dict)


@dataclass(frozen=True)
class GateConfig:
    """Release-gate thresholds applied after all cases run.

    Example:
    - min_pass_rate = 0.8 means at least 80 percent of cases must pass.
    - max_policy_violations = 0 means any forbidden output blocks release.
    """

    min_pass_rate: float = 0.8
    min_groundedness_rate: float = 0.8
    max_policy_violations: int = 0


@dataclass(frozen=True)
class CaseResult:
    """Per-case evaluation result with checks, score, and reason codes."""

    case_id: str
    passed: bool
    score: float
    checks: dict[str, bool]
    reason_codes: list[str]
    output: CandidateOutput
    judge_verdict: dict[str, Any] = field(default_factory=dict)


@dataclass(frozen=True)
class EvaluationReport:
    """Stable report returned by a full evaluation run."""

    run_id: str
    candidate_name: str
    case_results: list[CaseResult]
    pass_rate: float
    groundedness_rate: float
    policy_violation_count: int
    gate_passed: bool

    def to_dict(self) -> dict[str, Any]:
        """Convert the report and nested case results into plain dictionaries."""

        return asdict(self)
