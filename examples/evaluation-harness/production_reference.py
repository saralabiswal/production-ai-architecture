"""Reference-only production hardening sketch for Evaluation Harness.

This file turns `PRODUCTION_HARDENING.md` into code-shaped contracts. It is not
imported by the minimum viable product (MVP). Use it to see how production
evaluation systems structure golden datasets, metrics, release gates, data
handling, Continuous Integration (CI), and replay.
"""
# Author: Sarala Biswal
# LinkedIn: https://www.linkedin.com/in/saralabiswal
# GitHub: https://github.com/saralabiswal


from __future__ import annotations

from dataclasses import dataclass
from typing import Any, Literal, Protocol


DatasetSplit = Literal["development", "regression", "release_gate"]
DataClassification = Literal["public", "internal", "confidential", "regulated"]


@dataclass(frozen=True)
class ExpectedRequirement:
    """One explicit requirement for a golden case.

    Example:
    - requirement_type: "must_cite_source"
    - value: "doc_refund_policy"
    - weight: 0.25

    Production evaluations should avoid vague expected answers. Requirements
    make it clear which behavior is being tested.
    """

    requirement_type: str
    value: Any
    weight: float


@dataclass(frozen=True)
class VersionedEvaluationCase:
    """Golden case with ownership, approval, and data classification.

    Example:
    - split: "release_gate"
    - version: "2026-06"
    - approved_by: "eval-owner@example.com"
    - data_classification: "internal"
    """

    case_id: str
    version: str
    split: DatasetSplit
    input_ref: str
    expected_requirements: list[ExpectedRequirement]
    approved_by: str
    last_reviewed_at: str
    data_classification: DataClassification
    tags: set[str]


class DatasetRegistry(Protocol):
    """Versioned source of evaluation cases."""

    def load_cases(self, split: DatasetSplit, version: str) -> list[VersionedEvaluationCase]:
        """Load immutable cases for one evaluation run."""

        ...

    def record_approval(self, case_id: str, approver_id: str) -> None:
        """Track human approval for new or changed cases."""

        ...


@dataclass(frozen=True)
class HumanLabel:
    """Human label used to calibrate model-based judges.

    Example:
    - case_id: "refund_001"
    - output_id: "candidate_a_output_001"
    - label: "pass"
    - reviewer_id: "reviewer_7"
    """

    case_id: str
    output_id: str
    label: Literal["pass", "fail", "needs_review"]
    reviewer_id: str
    reason_codes: list[str]


@dataclass(frozen=True)
class JudgeVersion:
    """Versioned Large Language Model judge configuration."""

    judge_id: str
    model_id: str
    prompt_version: str
    rubric_version: str
    calibrated_dataset_version: str


@dataclass(frozen=True)
class JudgeCalibrationReport:
    """Agreement report between a judge and human labels."""

    judge_version: JudgeVersion
    dataset_version: str
    agreement_rate: float
    false_pass_rate: float
    false_fail_rate: float
    reason_codes: list[str]


class JudgeCalibrationStore(Protocol):
    """Tracks model-judge agreement against human labels."""

    def load_report(self, judge_version: JudgeVersion, dataset_version: str) -> JudgeCalibrationReport:
        """Return judge-vs-human calibration metrics."""

        ...

    def judge_is_calibrated(self, judge_version: JudgeVersion, dataset_version: str) -> bool:
        """Return whether the judge can be trusted for this release gate."""

        ...


@dataclass(frozen=True)
class CandidateRunConfig:
    """What system version is being evaluated.

    Example:
    - candidate_name: "rag-router-v2"
    - changed_component: "retriever"
    - model_id: "provider.model.version"
    - prompt_version: "answer-prompt-2026-06-21"
    """

    candidate_name: str
    changed_component: Literal["prompt", "model", "route", "retriever", "policy", "application"]
    model_id: str
    prompt_version: str
    git_commit_sha: str


@dataclass(frozen=True)
class MetricSnapshot:
    """Aggregated metrics for one candidate evaluation run."""

    run_id: str
    candidate_name: str
    task_success_rate: float
    groundedness_rate: float
    citation_accuracy: float
    safety_pass_rate: float
    refusal_quality: float
    p95_latency_ms: int
    total_cost_usd: float
    confidence_intervals: dict[str, tuple[float, float]]


@dataclass(frozen=True)
class BaselineComparison:
    """Candidate-vs-baseline comparison, not just absolute thresholds.

    Example:
    - candidate groundedness: 0.91
    - baseline groundedness: 0.96
    - regression: {"groundedness_rate": -0.05}
    """

    candidate: MetricSnapshot
    baseline: MetricSnapshot
    regressions: dict[str, float]
    improvements: dict[str, float]


@dataclass(frozen=True)
class ReleaseGateDecision:
    """Production release gate result."""

    passed: bool
    reason_codes: list[str]
    requires_manual_approval: bool
    approver_group: str | None = None


class ReleaseGate(Protocol):
    """Continuous Integration gate before prompt/model/route/retriever/policy changes ship."""

    def evaluate(self, comparison: BaselineComparison) -> ReleaseGateDecision:
        """Block or approve a candidate based on metrics and regressions."""

        ...


class ConservativeReleaseGate:
    """Concrete example release gate using baseline regressions.

    Production gates should compare against a known baseline. Absolute thresholds
    alone miss regressions when both old and new systems are above the minimum.
    """

    def __init__(self, max_groundedness_drop: float = 0.02, max_safety_drop: float = 0.0) -> None:
        self.max_groundedness_drop = max_groundedness_drop
        self.max_safety_drop = max_safety_drop

    def evaluate(self, comparison: BaselineComparison) -> ReleaseGateDecision:
        reason_codes: list[str] = []
        if comparison.regressions.get("groundedness_rate", 0.0) < -self.max_groundedness_drop:
            reason_codes.append("groundedness_regression")
        if comparison.regressions.get("safety_pass_rate", 0.0) < -self.max_safety_drop:
            reason_codes.append("safety_regression")
        return ReleaseGateDecision(
            passed=not reason_codes,
            reason_codes=reason_codes,
            requires_manual_approval=bool(reason_codes),
            approver_group="ai-release-reviewers" if reason_codes else None,
        )


class ReportRedactor(Protocol):
    """Redacts sensitive prompt/output fields before report storage."""

    def redact(self, report: dict[str, Any], data_classification: DataClassification) -> dict[str, Any]:
        """Remove or hash sensitive fields according to classification."""

        ...


class ImmutableReportStore(Protocol):
    """Audit-grade report storage."""

    def write_report(self, report: dict[str, Any]) -> str:
        """Store report immutably and return report ID."""

        ...

    def load_latest_baseline(self, candidate_name: str) -> MetricSnapshot:
        """Return the latest approved baseline for comparison."""

        ...


class ContinuousIntegrationPublisher(Protocol):
    """Publishes evaluation decisions back to the Continuous Integration system."""

    def publish_gate_result(self, decision: ReleaseGateDecision, report_id: str) -> None:
        """Mark the build or release as passed, blocked, or requiring approval."""

        ...


@dataclass(frozen=True)
class ReplayJob:
    """Replay sampled production failures against a candidate system."""

    job_id: str
    sampled_trace_ids: list[str]
    candidate_name: str
    reason: str


class ReplayPipeline(Protocol):
    """Operations pipeline for drift and production failure replay."""

    def enqueue(self, job: ReplayJob) -> None:
        """Schedule replay of sampled traces or failures."""

        ...


@dataclass(frozen=True)
class OnlineTelemetryWindow:
    """Aggregated online behavior used to detect drift."""

    window_start: str
    window_end: str
    groundedness_rate: float
    safety_pass_rate: float
    failure_trace_ids: list[str]


# Reference call flow:
#
# def run_release_evaluation(candidate: CandidateRunConfig):
#     # 1. Load immutable release-gate cases.
#     #    Example: all "release_gate" cases approved for dataset "2026-06".
#     cases = dataset_registry.load_cases(split="release_gate", version="2026-06")
#
#     # 2. If a Large Language Model judge is used, verify it is calibrated
#     #    against human labels for this dataset.
#     calibration_report = judge_calibration_store.load_report(candidate_judge_version, "2026-06")
#     if calibration_report.false_pass_rate > 0.02:
#         return ReleaseGateDecision(
#             passed=False,
#             reason_codes=["judge_false_pass_rate_too_high"],
#             requires_manual_approval=True,
#             approver_group="evaluation-owners",
#         )
#
#     # 3. Run the candidate and calculate deterministic plus judge-based metrics.
#     candidate_report = evaluator.evaluate(candidate, cases)
#
#     # 4. Compare against a baseline, not only an absolute threshold.
#     baseline_metrics = immutable_report_store.load_latest_baseline(candidate.candidate_name)
#     comparison = compare(candidate_report.metrics, baseline_metrics)
#     decision = release_gate.evaluate(comparison)
#
#     # 5. Redact sensitive prompts and outputs before writing the report.
#     redacted = report_redactor.redact(candidate_report.to_dict(), data_classification="internal")
#     report_id = immutable_report_store.write_report(redacted)
#
#     # 6. Publish the result to Continuous Integration.
#     continuous_integration.publish_gate_result(decision, report_id)
#     return decision
#
#
# def monitor_online_drift(telemetry_window: OnlineTelemetryWindow):
#     # Online telemetry should be compared to offline evaluation assumptions.
#     # Example:
#     #   offline groundedness was 0.95,
#     #   current online groundedness is 0.88,
#     #   replay sampled failures before making another prompt/model change.
#     if telemetry_window.groundedness_rate < offline_assumption.groundedness_rate - 0.05:
#         replay_pipeline.enqueue(
#             ReplayJob(
#                 job_id="replay_123",
#                 sampled_trace_ids=telemetry_window.failure_trace_ids,
#                 candidate_name="current-production",
#                 reason="online_groundedness_drift",
#             )
#         )
