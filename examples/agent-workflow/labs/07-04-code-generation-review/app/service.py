"""Main orchestration for the Code Generation and Review lab."""
# Author: Sarala Biswal
# LinkedIn: https://www.linkedin.com/in/saralabiswal
# GitHub: https://github.com/saralabiswal


from __future__ import annotations

from dataclasses import replace
from uuid import uuid4

from .audit import AuditLog
from .generator import DeterministicCodeGenerator
from .policy import evaluate_request, evaluate_review
from .repository import InMemoryCodeRepository
from .review import StaticCodeReviewer
from .schemas import (
    AuditEvent,
    CodeGenerationRequest,
    CodeGenerationResult,
    GeneratedChange,
    ReviewDecision,
    ReviewFinding,
    TestResult,
)
from .testing import DeterministicTestRunner


class CodeGenerationReviewService:
    """Run one generated-code review workflow."""

    def __init__(
        self,
        repository: InMemoryCodeRepository | None = None,
        generator: DeterministicCodeGenerator | None = None,
        reviewer: StaticCodeReviewer | None = None,
        test_runner: DeterministicTestRunner | None = None,
        audit: AuditLog | None = None,
    ) -> None:
        """Wire replaceable boundaries for generation, review, tests, and audit."""

        self.repository = repository or InMemoryCodeRepository()
        self.generator = generator or DeterministicCodeGenerator()
        self.reviewer = reviewer or StaticCodeReviewer()
        self.test_runner = test_runner or DeterministicTestRunner()
        self.audit = audit or AuditLog()
        self._idempotency_results: dict[str, CodeGenerationResult] = {}

    def run(self, request: CodeGenerationRequest) -> CodeGenerationResult:
        """Sequence 02-16: execute the code generation review path.

        Purpose: generated code must pass request policy, static review, merge
        policy, optional human review, tests, and audit before it can land.
        """

        # Gate 0: idempotency protects retries from generating, testing, or
        # merging a second time.
        replayed = self._idempotency_results.get(request.idempotency_key)
        if replayed:
            return replace(replayed, replayed=True)

        trace_id = f"trace_{uuid4().hex[:12]}"

        # Gate 1: request policy runs before reading repository context.
        request_decision = evaluate_request(request)
        if not request_decision.allowed:
            return self._finish(
                request,
                status="policy_denied",
                output={"message": "request denied before repository context loading"},
                changes=[],
                findings=[],
                decision=request_decision,
                test_results=[],
                trace_id=trace_id,
            )

        # Sequence 04: load only explicit target files into generation context.
        snapshots = self.repository.snapshot(request.target_files)

        # Sequence 05: generated code is inspectable output, not permission to
        # merge. Everything after this point treats generated code as untrusted.
        changes = self.generator.generate(request, snapshots)

        # Sequence 06 / Gate 2-4: static review finds blockers and review-worthy
        # warnings before tests or merge.
        findings = self.reviewer.review(changes)

        # Sequence 07: policy converts findings into a deterministic decision.
        review_decision = evaluate_review(changes, findings)
        if not review_decision.allowed:
            return self._finish(
                request,
                status="policy_denied",
                output={"message": "generated code failed static review policy"},
                changes=changes,
                findings=findings,
                decision=review_decision,
                test_results=[],
                trace_id=trace_id,
            )

        # Gate 5: warning findings require human review and do not auto-merge.
        if review_decision.review_required:
            return self._finish(
                request,
                status="needs_review",
                output={
                    "message": "generated code requires human review before merge",
                    "changed_files": [change.path for change in changes],
                },
                changes=changes,
                findings=findings,
                decision=review_decision,
                test_results=[],
                trace_id=trace_id,
            )

        # Gate 6: default mode returns a clean generated change for pull-request
        # review without writing to the repository.
        if not request.auto_merge:
            return self._finish(
                request,
                status="review_ready",
                output={
                    "message": "generated code passed automated review; auto_merge is false",
                    "changed_files": [change.path for change in changes],
                },
                changes=changes,
                findings=findings,
                decision=review_decision,
                test_results=[],
                trace_id=trace_id,
            )

        # Sequence 12 / Gate 7: tests run before merge.
        test_results = self.test_runner.run(changes)
        if any(result.status != "passed" for result in test_results):
            return self._finish(
                request,
                status="tests_failed",
                output={"message": "generated code failed tests and was not merged"},
                changes=changes,
                findings=findings,
                decision=review_decision,
                test_results=test_results,
                trace_id=trace_id,
            )

        # Sequence 14: merge only after policy, review, and tests pass.
        self.repository.merge(changes)
        return self._finish(
            request,
            status="merged",
            output={
                "message": "generated code merged after automated review and tests passed",
                "changed_files": [change.path for change in changes],
                "merge_count": self.repository.merge_count,
            },
            changes=changes,
            findings=findings,
            decision=review_decision,
            test_results=test_results,
            trace_id=trace_id,
        )

    def _finish(
        self,
        request: CodeGenerationRequest,
        status: str,
        output: dict,
        changes: list[GeneratedChange],
        findings: list[ReviewFinding],
        decision: ReviewDecision,
        test_results: list[TestResult],
        trace_id: str,
    ) -> CodeGenerationResult:
        """Sequence 15-16: save terminal result, audit it, and return response."""

        result = CodeGenerationResult(
            request_id=request.request_id,
            status=status,
            output=output,
            changes=changes,
            findings=findings,
            decision=decision,
            test_results=test_results,
            trace_id=trace_id,
        )
        self._idempotency_results[request.idempotency_key] = result
        self.audit.write(
            AuditEvent(
                request_id=request.request_id,
                status=status,
                changed_files=[change.path for change in changes],
                reason_codes=list(decision.reason_codes),
            )
        )
        return result
