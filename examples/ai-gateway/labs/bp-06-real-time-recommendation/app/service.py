"""Main orchestration for the Real-time AI Recommendation lab."""
# Author: Sarala Biswal
# LinkedIn: https://www.linkedin.com/in/saralabiswal
# GitHub: https://github.com/saralabiswal


from __future__ import annotations

from dataclasses import replace

from .audit import AuditLog
from .candidates import CandidateStore
from .fallback import popular_fallback
from .features import InMemoryFeatureStore
from .policy import eligible_items, evaluate_request
from .ranking import DeterministicRanker
from .schemas import (
    AuditEvent,
    RecommendationRequest,
    RecommendationResponse,
    RankedRecommendation,
)


class RealTimeRecommendationService:
    """Serve low-latency recommendations through deterministic control gates."""

    def __init__(
        self,
        features: InMemoryFeatureStore | None = None,
        candidates: CandidateStore | None = None,
        ranker: DeterministicRanker | None = None,
        audit: AuditLog | None = None,
    ) -> None:
        self.features = features or InMemoryFeatureStore()
        self.candidates = candidates or CandidateStore()
        self.ranker = ranker or DeterministicRanker()
        self.audit = audit or AuditLog()
        self._idempotency_results: dict[str, RecommendationResponse] = {}

    def recommend(self, request: RecommendationRequest) -> RecommendationResponse:
        """Sequence 02-12: serve one recommendation request.

        Purpose: keep real-time serving explicit: idempotency, request policy,
        feature read, candidate retrieval, eligibility filters, ranking,
        fallback, audit, and stable response shape.
        """

        # Gate 0: retries should not recompute or duplicate audit writes.
        replayed = self._idempotency_results.get(request.idempotency_key)
        if replayed:
            return replace(replayed, replayed=True)

        # Gate 1: malformed requests stop before feature or candidate reads.
        request_errors = evaluate_request(request)
        if request_errors:
            return self._finish(
                request,
                status="policy_denied",
                recommendations=[],
                reason_codes=request_errors,
            )

        # Gate 2: if the budget is too small for personalized ranking, return a
        # safe popular fallback. This models real-time systems that must respond
        # inside strict page-render deadlines.
        if request.latency_budget_ms < 25:
            fallback = popular_fallback(self.candidates.items, request.limit)
            return self._finish(
                request,
                status="fallback",
                recommendations=fallback,
                reason_codes=["latency_budget_too_small"],
            )

        # Sequence 04-05: read online features and retrieve candidates.
        user_features = self.features.get(request.user_id)
        candidates = self.candidates.retrieve(request)

        # Gate 3-5: deterministic eligibility filters run before ranking.
        eligible, filter_reason_codes = eligible_items(candidates, user_features)
        if not eligible:
            fallback = popular_fallback(self.candidates.items, request.limit)
            return self._finish(
                request,
                status="fallback",
                recommendations=fallback,
                reason_codes=["no_eligible_candidates", *filter_reason_codes],
            )

        # Sequence 07: rank only eligible candidates.
        ranked = self.ranker.rank(eligible, user_features, request.limit)
        return self._finish(
            request,
            status="served",
            recommendations=ranked,
            reason_codes=filter_reason_codes,
        )

    def _finish(
        self,
        request: RecommendationRequest,
        status: str,
        recommendations: list[RankedRecommendation],
        reason_codes: list[str],
    ) -> RecommendationResponse:
        """Sequence 10-12: audit, save idempotency result, and return response."""

        audit_event_id = self.audit.write(
            AuditEvent(
                request_id=request.request_id,
                user_id=request.user_id,
                status=status,
                recommended_item_ids=[item.item_id for item in recommendations],
                reason_codes=list(reason_codes),
                latency_budget_ms=request.latency_budget_ms,
            )
        )
        response = RecommendationResponse(
            request_id=request.request_id,
            status=status,
            recommendations=recommendations,
            reason_codes=reason_codes,
            audit_event_id=audit_event_id,
        )
        self._idempotency_results[request.idempotency_key] = response
        return response
