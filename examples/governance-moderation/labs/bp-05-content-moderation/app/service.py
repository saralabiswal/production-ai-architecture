"""Main orchestration for the AI Content Moderation lab."""
# Author: Sarala Biswal
# LinkedIn: https://www.linkedin.com/in/saralabiswal
# GitHub: https://github.com/saralabiswal


from __future__ import annotations

from dataclasses import replace

from .audit import AuditLog, hash_content
from .classifier import DeterministicContentClassifier
from .policy import ContentModerationPolicy
from .reputation import UserStrikeStore
from .review import QuarantineStore, ReviewQueue
from .schemas import (
    AppealResult,
    ContentModerationRequest,
    EvidencePacket,
    ModerationDecision,
    ModerationResult,
    ModerationSignal,
)


class ContentModerationService:
    """Moderate user-generated content through deterministic governance gates."""

    def __init__(
        self,
        classifier: DeterministicContentClassifier | None = None,
        policy: ContentModerationPolicy | None = None,
        review_queue: ReviewQueue | None = None,
        quarantine: QuarantineStore | None = None,
        strikes: UserStrikeStore | None = None,
        audit: AuditLog | None = None,
    ) -> None:
        """Wire replaceable moderation boundaries."""

        self.classifier = classifier or DeterministicContentClassifier()
        self.policy = policy or ContentModerationPolicy()
        self.review_queue = review_queue or ReviewQueue()
        self.quarantine = quarantine or QuarantineStore()
        self.strikes = strikes or UserStrikeStore()
        self.audit = audit or AuditLog()
        self._idempotency_results: dict[str, ModerationResult] = {}
        self._results_by_content_id: dict[str, ModerationResult] = {}

    def moderate(self, request: ContentModerationRequest) -> ModerationResult:
        """Sequence 02-13: moderate one piece of user-generated content."""

        # Gate 0: replay prevents duplicate review queue items, duplicate
        # quarantine writes, duplicate strikes, and duplicate audit events.
        replayed = self._idempotency_results.get(request.idempotency_key)
        if replayed:
            return replace(replayed, replayed=True)

        # Sequence 04: classifier returns zero or more safety signals.
        signals = self.classifier.classify(request.content)

        # Sequence 05-06: channel-aware policy turns signals into an action.
        prior_strikes = self.strikes.count(request.user_id)
        decision = self.policy.decide(request, signals, prior_strikes)

        evidence = None
        review_item_id = None

        # Gate 6: review, block, and escalation decisions get evidence packets.
        if decision.action in {"review", "block", "escalate"}:
            evidence = self._evidence(request, signals, decision)

        # Gate 7: review and escalation enter a queue. Blocks are quarantined but
        # do not require normal review in this MVP.
        if decision.action in {"review", "escalate"} and evidence is not None:
            status = "escalated" if decision.action == "escalate" else "pending"
            review_item = self.review_queue.add(evidence, status=status)
            review_item_id = review_item.item_id

        # Gate 8: blocked or escalated content is quarantined so it is not shown
        # while operations or safety teams handle it.
        if decision.action in {"block", "escalate"}:
            self.quarantine.add(request.content_id)

        # Gate 9: only block and escalation create strikes. Review is not final
        # enough to count as a strike in this lab.
        user_strikes = prior_strikes
        if decision.action in {"block", "escalate"}:
            user_strikes = self.strikes.add(request.user_id)

        event = self.audit.write(request, decision)
        result = ModerationResult(
            content_id=request.content_id,
            status=decision.action,
            decision=decision,
            signals=signals,
            evidence_packet=evidence,
            review_item_id=review_item_id,
            audit_event_id=event.event_id,
            user_strikes=user_strikes,
        )
        self._idempotency_results[request.idempotency_key] = result
        self._results_by_content_id[request.content_id] = result
        return result

    def resolve_review(self, item_id: str, reviewer_id: str, outcome: str, notes: str = ""):
        """Resolve a pending review item."""

        return self.review_queue.resolve(item_id, reviewer_id, outcome, notes)

    def appeal(self, request: ContentModerationRequest, reason: str) -> AppealResult:
        """Sequence 14-18: create an appeal item for previously moderated content."""

        prior = self._results_by_content_id[request.content_id]
        appeal_decision = ModerationDecision(
            action="review",
            reason_codes=[*prior.decision.reason_codes, "appeal_requested"],
            policy_version=prior.decision.policy_version,
        )
        evidence = EvidencePacket(
            content_id=request.content_id,
            content_hash=hash_content(request.content),
            excerpt=reason[:240],
            signals=prior.signals,
            decision=appeal_decision,
        )
        review_item = self.review_queue.add(evidence, status="appeal_pending")
        event = self.audit.write(request, appeal_decision)
        return AppealResult(
            content_id=request.content_id,
            status="appeal_pending",
            review_item_id=review_item.item_id,
            audit_event_id=event.event_id,
        )

    def _evidence(
        self,
        request: ContentModerationRequest,
        signals: list[ModerationSignal],
        decision: ModerationDecision,
    ) -> EvidencePacket:
        """Sequence 07: build limited evidence for reviewers and audit."""

        return EvidencePacket(
            content_id=request.content_id,
            content_hash=hash_content(request.content),
            excerpt=request.content[:240],
            signals=signals,
            decision=decision,
        )
