"""Main orchestration for the dynamic pricing engine."""
# Author: Sarala Biswal
# LinkedIn: https://www.linkedin.com/in/saralabiswal
# GitHub: https://github.com/saralabiswal


from __future__ import annotations

from dataclasses import replace

from .audit import AuditLog
from .guardrails import PricingGuardrails
from .recommender import PricingRecommender
from .review import PricingReviewQueue
from .schemas import PricingDecision, PricingRequest


class DynamicPricingService:
    """Recommend price, apply guardrails, route review, audit, replay."""

    def __init__(
        self,
        review: PricingReviewQueue | None = None,
        audit: AuditLog | None = None,
    ) -> None:
        self.recommender = PricingRecommender()
        self.guardrails = PricingGuardrails()
        self.review = review or PricingReviewQueue()
        self.audit = audit or AuditLog()
        self._idempotency_results: dict[str, PricingDecision] = {}

    def price(self, request: PricingRequest) -> PricingDecision:
        """Sequence 01-06: governed pricing decision."""

        # Idempotency keeps retries safe. If the same upstream workflow retries
        # the same request, the service returns the original decision instead
        # of creating duplicate review packets or audit events.
        replayed = self._idempotency_results.get(request.idempotency_key)
        if replayed:
            return replace(replayed, replayed=True)

        # First get the model-like recommendation. In this lab it is a
        # deterministic rule model; in production this boundary could call a
        # trained pricing model or optimization service.
        recommendation = self.recommender.recommend(request)

        # Then apply deterministic controls. This is the important architectural
        # separation: the recommender proposes, but policy decides whether the
        # proposal can be approved, denied, capped, or reviewed.
        status, approved_price, reasons = self.guardrails.evaluate(request, recommendation)

        # Human review is a first-class outcome, not an exception. High-impact
        # or fairness-sensitive price changes become review packets with reason
        # codes a reviewer can inspect.
        review_id = None
        if status == "needs_review":
            review_id = self.review.enqueue(request, reasons).review_id
        return self._finish(request, status, approved_price, review_id, reasons)

    def _finish(
        self,
        request: PricingRequest,
        status: str,
        approved_price: int | None,
        review_id: str | None,
        reason_codes: list[str],
    ) -> PricingDecision:
        """Write audit and save idempotency result in one place."""

        # Audit is written once per new request, after the final status is known.
        # Replayed requests return the saved decision and do not write again.
        event = self.audit.write(request, status, reason_codes)
        decision = PricingDecision(
            request_id=request.request_id,
            status=status,
            approved_price_cents=approved_price,
            review_id=review_id,
            reason_codes=list(reason_codes),
            audit_event_id=event.event_id,
        )
        self._idempotency_results[request.idempotency_key] = decision
        return decision
