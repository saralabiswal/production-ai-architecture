"""Main orchestration for live streaming content moderation."""
# Author: Sarala Biswal
# LinkedIn: https://www.linkedin.com/in/saralabiswal
# GitHub: https://github.com/saralabiswal


from __future__ import annotations

from dataclasses import replace

from .audit import AuditLog
from .classifier import LiveStreamClassifier
from .policy import LiveModerationPolicy
from .reputation import StreamStrikeStore
from .review import ReviewQueue
from .schemas import ModerationResult, StreamSegment

REVIEW_ACTIONS = {"blur_segment", "mute_segment", "remove_segment", "terminate_stream"}
STRIKE_ACTIONS = {"blur_segment", "mute_segment", "remove_segment", "terminate_stream"}


class LiveStreamingModerationService:
    """Classify segments, choose live actions, review, audit, and replay."""

    def __init__(
        self,
        review: ReviewQueue | None = None,
        strikes: StreamStrikeStore | None = None,
        audit: AuditLog | None = None,
    ) -> None:
        self.classifier = LiveStreamClassifier()
        self.policy = LiveModerationPolicy()
        self.review = review or ReviewQueue()
        self.strikes = strikes or StreamStrikeStore()
        self.audit = audit or AuditLog()
        self._idempotency_results: dict[str, ModerationResult] = {}

    def moderate_segment(self, segment: StreamSegment) -> ModerationResult:
        """Sequence 01-06: moderate one live stream segment."""

        # Gate 0: streaming platforms retry event delivery. Idempotency ensures a
        # repeated segment does not create duplicate reviews, strikes, or audit
        # events.
        replayed = self._idempotency_results.get(segment.idempotency_key)
        if replayed:
            return replace(replayed, replayed=True)

        signals = self.classifier.classify(segment)
        prior_strikes = self.strikes.count(segment.creator_id)
        decision = self.policy.decide(segment, signals, prior_strikes)

        review_id = None
        if decision.action in REVIEW_ACTIONS:
            review_id = self.review.enqueue(segment, decision.reason_codes).review_id

        creator_strikes = prior_strikes
        if decision.action in STRIKE_ACTIONS:
            creator_strikes = self.strikes.add(segment.creator_id)

        event = self.audit.write(segment, decision.action, decision.reason_codes)
        result = ModerationResult(
            stream_id=segment.stream_id,
            segment_id=segment.segment_id,
            action=decision.action,
            signals=signals,
            reason_codes=list(decision.reason_codes),
            review_id=review_id,
            audit_event_id=event.event_id,
            creator_strikes=creator_strikes,
        )
        self._idempotency_results[segment.idempotency_key] = result
        return result
