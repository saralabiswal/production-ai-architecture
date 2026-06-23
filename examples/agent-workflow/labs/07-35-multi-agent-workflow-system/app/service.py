"""Main orchestration for multi-agent workflows."""
# Author: Sarala Biswal
# LinkedIn: https://www.linkedin.com/in/saralabiswal
# GitHub: https://github.com/saralabiswal


from __future__ import annotations

from dataclasses import replace

from .agents import AgentRegistry
from .audit import AuditLog
from .planner import MultiAgentPlanner
from .policy import WorkflowPolicy
from .review import WorkflowReviewQueue
from .scheduler import AgentScheduler
from .schemas import WorkflowDecision, WorkflowRequest


class MultiAgentWorkflowService:
    """Plan, schedule, reconcile, review, audit, and replay multi-agent work."""

    def __init__(
        self,
        registry: AgentRegistry | None = None,
        review: WorkflowReviewQueue | None = None,
        audit: AuditLog | None = None,
    ) -> None:
        self.policy = WorkflowPolicy()
        self.planner = MultiAgentPlanner()
        self.scheduler = AgentScheduler(registry)
        self.review = review or WorkflowReviewQueue()
        self.audit = audit or AuditLog()
        self._idempotency_results: dict[str, WorkflowDecision] = {}

    def run(self, request: WorkflowRequest) -> WorkflowDecision:
        """Sequence 01-10: run one multi-agent workflow."""

        # Gate 0: multi-agent workflows can have many side effects. Replaying the
        # stored decision prevents retry storms from running agents twice.
        replayed = self._idempotency_results.get(request.idempotency_key)
        if replayed:
            return replace(replayed, replayed=True)

        allowed, request_reasons = self.policy.evaluate_request(request)
        if not allowed:
            return self._finish(request, "policy_denied", [], request_reasons, None)

        plan = self.planner.plan(request)
        run_status, results, run_reasons = self.scheduler.run(request, plan)
        if run_status != "completed":
            return self._finish(request, "blocked", results, [*request_reasons, *run_reasons], None)

        result_status, result_reasons = self.policy.evaluate_results(results)
        reasons = [*request_reasons, *run_reasons, *result_reasons]

        review_id = None
        if result_status == "needs_review":
            review_id = self.review.enqueue(request, reasons).review_id

        return self._finish(request, result_status, results, reasons, review_id)

    def _finish(
        self,
        request: WorkflowRequest,
        status: str,
        results,
        reason_codes: list[str],
        review_id: str | None,
    ) -> WorkflowDecision:
        """Write audit and save idempotency result in one place."""

        event = self.audit.write(request, status, results, reason_codes)
        decision = WorkflowDecision(
            request_id=request.request_id,
            status=status,
            results=list(results),
            reason_codes=list(reason_codes),
            review_id=review_id,
            audit_event_id=event.event_id,
        )
        self._idempotency_results[request.idempotency_key] = decision
        return decision
