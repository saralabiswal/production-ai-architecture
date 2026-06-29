"""Main orchestration for the Automated Code Migration lab."""
# Author: Sarala Biswal
# LinkedIn: https://www.linkedin.com/in/saralabiswal
# GitHub: https://github.com/saralabiswal


from __future__ import annotations

from dataclasses import replace

from .audit import AuditLog
from .planner import MigrationPlanner
from .policy import evaluate_findings, evaluate_request
from .repository import InMemoryRepository
from .review import MigrationReviewer
from .schemas import MigrationRequest, MigrationResult
from .testing import MigrationTestRunner
from .transform import MigrationTransformEngine


class AutomatedCodeMigrationService:
    """Run a bounded automated code migration workflow."""

    def __init__(
        self,
        repository: InMemoryRepository | None = None,
        planner: MigrationPlanner | None = None,
        transformer: MigrationTransformEngine | None = None,
        reviewer: MigrationReviewer | None = None,
        test_runner: MigrationTestRunner | None = None,
        audit: AuditLog | None = None,
    ) -> None:
        self.repository = repository or InMemoryRepository()
        self.planner = planner or MigrationPlanner()
        self.transformer = transformer or MigrationTransformEngine()
        self.reviewer = reviewer or MigrationReviewer()
        self.test_runner = test_runner or MigrationTestRunner()
        self.audit = audit or AuditLog()
        self._idempotency_results: dict[str, MigrationResult] = {}

    def run(self, request: MigrationRequest) -> MigrationResult:
        """Sequence 02-15: execute one migration request."""

        # Gate 0: retries return the same terminal result without duplicate merge
        # or audit writes.
        replayed = self._idempotency_results.get(request.idempotency_key)
        if replayed:
            return replace(replayed, replayed=True)

        policy_errors = evaluate_request(request)
        if policy_errors:
            return self._finish(request, "policy_denied", None, [], [], [], policy_errors)

        files = self.repository.snapshot(request.target_files)
        plan = self.planner.plan(request, files)
        changes = self.transformer.transform(plan, files)
        findings = self.reviewer.review(changes)
        allowed, review_required, reason_codes = evaluate_findings(changes, findings)

        if not allowed:
            return self._finish(request, "policy_denied", plan, changes, findings, [], reason_codes)
        if review_required:
            return self._finish(request, "needs_review", plan, changes, findings, [], reason_codes)
        if not request.auto_merge:
            return self._finish(request, "review_ready", plan, changes, findings, [], reason_codes)

        test_results = self.test_runner.run(changes)
        if any(result.status != "passed" for result in test_results):
            return self._finish(request, "tests_failed", plan, changes, findings, test_results, ["tests_failed"])

        self.repository.merge(changes)
        return self._finish(request, "merged", plan, changes, findings, test_results, ["merged"])

    def _finish(self, request, status, plan, changes, findings, test_results, reason_codes):
        event = self.audit.write(request, status, changes, reason_codes)
        result = MigrationResult(
            request_id=request.request_id,
            status=status,
            plan=plan,
            changes=changes,
            findings=findings,
            test_results=test_results,
            reason_codes=list(reason_codes),
            audit_event_id=event.event_id,
        )
        self._idempotency_results[request.idempotency_key] = result
        return result
