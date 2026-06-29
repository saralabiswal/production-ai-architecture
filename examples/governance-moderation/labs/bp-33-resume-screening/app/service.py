"""Main orchestration for resume screening."""
# Author: Sarala Biswal
# LinkedIn: https://www.linkedin.com/in/saralabiswal
# GitHub: https://github.com/saralabiswal


from __future__ import annotations

from dataclasses import replace

from .audit import AuditLog
from .policy import ScreeningPolicy
from .redaction import ResumeRedactor
from .review import ScreeningReviewQueue
from .schemas import ScreeningDecision, ScreeningRequest
from .scoring import ResumeScorer


class ResumeScreeningService:
    """Screen candidates through redaction, scoring, policy, review, and audit."""

    def __init__(
        self,
        review: ScreeningReviewQueue | None = None,
        audit: AuditLog | None = None,
    ) -> None:
        self.redactor = ResumeRedactor()
        self.scorer = ResumeScorer()
        self.policy = ScreeningPolicy()
        self.review = review or ScreeningReviewQueue()
        self.audit = audit or AuditLog()
        self._idempotency_results: dict[str, ScreeningDecision] = {}

    def screen(self, request: ScreeningRequest) -> ScreeningDecision:
        """Sequence 01-07: screen one resume for one role."""

        # Gate 0: at 100K applications per week, retries are normal. The
        # idempotency key ensures a retry returns the original outcome without
        # duplicating review packets or audit records.
        replayed = self._idempotency_results.get(request.idempotency_key)
        if replayed:
            return replace(replayed, replayed=True)

        # Gate 1: remove protected attributes before the score is calculated.
        redacted_resume, redaction_reasons = self.redactor.redact(request.resume)

        # Gate 2: score only explicit, job-relevant criteria. The scorer returns
        # both the numeric score and the evidence behind that score.
        score = self.scorer.score(redacted_resume, request.job)

        # Gate 3: policy converts the score into a recruiting workflow status.
        status, reasons = self.policy.decide(score, redaction_reasons)

        # Gate 4: borderline candidates enter human review instead of being
        # silently rejected or accepted by automation.
        review_id = None
        if status == "needs_review":
            review_id = self.review.enqueue(request, score, reasons).review_id

        # Gate 5: audit captures the final status and reason codes.
        event = self.audit.write(request, status, score.score, reasons)
        decision = ScreeningDecision(
            request_id=request.request_id,
            candidate_id=request.resume.candidate_id,
            status=status,
            score=score.score,
            reason_codes=list(reasons),
            review_id=review_id,
            audit_event_id=event.event_id,
        )
        self._idempotency_results[request.idempotency_key] = decision
        return decision

    def screen_batch(self, requests: list[ScreeningRequest]) -> list[ScreeningDecision]:
        """Screen a batch while preserving input order for downstream joins."""

        return [self.screen(request) for request in requests]
