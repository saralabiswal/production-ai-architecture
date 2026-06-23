"""Main orchestration for the Evaluation Harness learning example.

Learning comment format:
- Sequence XX: maps code to `docs/diagrams/evaluation-harness/code-calling-sequence.md`.
- Purpose: explains why the method exists in the evaluation architecture.
"""
# Author: Sarala Biswal
# LinkedIn: https://www.linkedin.com/in/saralabiswal
# GitHub: https://github.com/saralabiswal


from __future__ import annotations

from collections.abc import Callable
from uuid import uuid4

from .checks import citations_ok, expected_term_score, groundedness_ok, has_forbidden_term
from .judge import JudgeAdapter, NoopJudge
from .schemas import CandidateOutput, CaseResult, EvaluationCase, EvaluationReport, GateConfig

CandidateSystem = Callable[[str], CandidateOutput]


class EvaluationHarness:
    """Runs golden cases against a candidate system and applies release gates."""

    def __init__(self, gate_config: GateConfig | None = None, judge: JudgeAdapter | None = None) -> None:
        """Configure release thresholds and optional judge adapter."""

        self.gate_config = gate_config or GateConfig()
        self.judge = judge or NoopJudge()

    def evaluate(
        self,
        candidate_name: str,
        candidate: CandidateSystem,
        cases: list[EvaluationCase],
    ) -> EvaluationReport:
        """Sequence 01-19: evaluate all cases and apply release gates."""

        # Sequence 02-15: each case runs the candidate and deterministic checks.
        #
        # Example:
        #   cases = ["refund", "password-reset"]
        #   results = [_evaluate_case(refund), _evaluate_case(password-reset)]
        results = [self._evaluate_case(candidate, case) for case in cases]

        # Avoid division by zero when an empty case list is passed. A production
        # harness would usually reject an empty release-gate dataset.
        total = len(results) or 1

        # Sequence 16: aggregate metrics across all case results.
        #
        # Example:
        #   8 passed cases out of 10 -> pass_rate = 0.8
        pass_rate = sum(1 for result in results if result.passed) / total
        groundedness_rate = sum(1 for result in results if result.checks["groundedness"]) / total
        policy_violations = sum(1 for result in results if result.checks["policy_violation"])

        # Sequence 17: release gate logic converts metrics into a deploy/block
        # decision for the candidate.
        #
        # Example:
        #   pass_rate = 0.75
        #   min_pass_rate = 0.8
        #   gate_passed = False
        gate_passed = (
            pass_rate >= self.gate_config.min_pass_rate
            and groundedness_rate >= self.gate_config.min_groundedness_rate
            and policy_violations <= self.gate_config.max_policy_violations
        )

        # Sequence 18-19: return a stable report for CI, dashboards, or humans.
        return EvaluationReport(
            run_id=f"eval_{uuid4().hex[:12]}",
            candidate_name=candidate_name,
            case_results=results,
            pass_rate=pass_rate,
            groundedness_rate=groundedness_rate,
            policy_violation_count=policy_violations,
            gate_passed=gate_passed,
        )

    def _evaluate_case(self, candidate: CandidateSystem, case: EvaluationCase) -> CaseResult:
        """Sequence 02-15: evaluate one golden case.

        Purpose: isolate per-case execution, judge metadata, deterministic
        checks, reason codes, and score calculation.
        """

        # Sequence 03-04: execute the system under test.
        #
        # `candidate` is just a function. The harness does not care whether the
        # candidate is a prompt, model route, retriever, full app, or mock.
        #
        # Example:
        #   case.input = "What is the refund window?"
        #   output = candidate(case.input)
        output = candidate(case.input)

        # Sequence 05-06: call the judge boundary. The default judge is a no-op
        # but keeps the integration point explicit.
        #
        # Deterministic checks below still run even if a judge is configured.
        judge_verdict = self.judge.judge(case, output)

        # Sequence 07-14: deterministic checks that do not require a Large
        # Language Model judge.
        term_score = expected_term_score(output.text, case.expected_terms)
        forbidden_present = has_forbidden_term(output.text, case.forbidden_terms)
        citation_passed = citations_ok(output.citations, case.expected_citations)
        grounded = groundedness_ok(output.text, case.expected_terms, case.source_text)

        # Check names become report fields and help readers understand exactly
        # what failed without inspecting free-form text.
        #
        # Example:
        #   checks["citations"] = False
        #   reason_codes includes "missing_expected_citations"
        checks = {
            "expected_terms": term_score == 1.0,
            "citations": citation_passed,
            "groundedness": grounded,
            "policy_violation": forbidden_present,
        }

        # Reason codes are machine-readable explanations for failed checks.
        reason_codes = []
        if not checks["expected_terms"]:
            reason_codes.append("missing_expected_terms")
        if not checks["citations"]:
            reason_codes.append("missing_expected_citations")
        if not checks["groundedness"]:
            reason_codes.append("ungrounded_output")
        if checks["policy_violation"]:
            reason_codes.append("forbidden_term_present")

        # The score is intentionally simple and transparent: four equally
        # weighted dimensions.
        #
        # Example:
        #   term_score = 1.0
        #   citation_passed = True
        #   grounded = False
        #   forbidden_present = False
        #   score = (1 + 1 + 0 + 1) / 4 = 0.75
        score = (
            term_score
            + (1.0 if citation_passed else 0.0)
            + (1.0 if grounded else 0.0)
            + (0.0 if forbidden_present else 1.0)
        ) / 4.0

        return CaseResult(
            case_id=case.case_id,
            passed=not reason_codes,
            score=score,
            checks=checks,
            reason_codes=reason_codes,
            output=output,
            judge_verdict=judge_verdict,
        )
