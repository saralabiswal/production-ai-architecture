"""Main orchestration for the Governance Moderation learning example.

Learning comment format:
- Sequence XX: maps code to `docs/diagrams/governance-moderation/code-calling-sequence.md`.
- Purpose: explains why the method exists in the governance architecture.
"""
# Author: Sarala Biswal
# LinkedIn: https://www.linkedin.com/in/saralabiswal
# GitHub: https://github.com/saralabiswal


from __future__ import annotations

from uuid import uuid4

from .audit import AuditLog, hash_content
from .classifier import SafetyClassifier
from .policy import ModerationPolicy
from .review import ReviewQueue
from .schemas import AppealResult, EvidencePacket, ModerationRequest, ModerationResult, PolicyDecision


class GovernanceModerationService:
    """Coordinates moderation classification, policy, review, and audit."""

    def __init__(
        self,
        classifier: SafetyClassifier | None = None,
        policy: ModerationPolicy | None = None,
        review_queue: ReviewQueue | None = None,
        audit_log: AuditLog | None = None,
    ) -> None:
        """Wire classifier, policy, review queue, and audit dependencies."""

        # Each dependency can be injected by tests or replaced by a production
        # implementation.
        #
        # Example:
        #   classifier = SafetyClassifier() for deterministic local tests
        #   classifier = CloudSafetyClassifier(...) in a real deployment
        self.classifier = classifier or SafetyClassifier()
        self.policy = policy or ModerationPolicy()
        self.review_queue = review_queue or ReviewQueue()
        self.audit_log = audit_log or AuditLog()
        # Store latest result by content ID so an appeal can reuse the original
        # classification and policy decision.
        self.results_by_content_id: dict[str, ModerationResult] = {}

    def moderate(self, request: ModerationRequest) -> ModerationResult:
        """Sequence 02-12: moderate content through policy, review, and audit.

        Purpose: keep classification, action selection, evidence creation,
        review queue routing, audit writing, and result shaping explicit.
        """

        # Sequence 03-04: classify content before policy action is selected.
        #
        # Example:
        #   "This contains medical diagnosis advice"
        #   -> Classification(category="medical", severity="medium")
        classification = self.classifier.classify(request.content)

        # Sequence 05-06: deterministic policy maps classification to action.
        #
        # Example:
        #   severity="medium" -> action="review"
        #   severity="high" -> action="block"
        decision = self.policy.decide(classification)
        evidence = None
        review_item_id = None

        # Sequence 07a: review/block/escalate actions get evidence packets.
        # Safe allows do not need review evidence.
        #
        # Example:
        #   action="allow" -> evidence stays None
        #   action="review" -> evidence contains hash, excerpt, classification
        if decision.action in {"review", "block", "escalate"}:
            evidence = self._evidence(request, classification, decision)

        # Sequence 08b-09b: only review and escalation enter the review queue.
        # Blocks get evidence and audit, but no normal review item in this MVP.
        #
        # Example:
        #   action="review" -> status="pending"
        #   action="escalate" -> status="escalated"
        #   action="block" -> review_item_id remains None
        if decision.action in {"review", "escalate"} and evidence is not None:
            review_status = "escalated" if decision.action == "escalate" else "pending"
            review_item = self.review_queue.add(evidence, status=review_status)
            review_item_id = review_item.item_id

        # Sequence 10-11: every moderation decision writes an audit event.
        #
        # This includes allowed content. For governance, "we allowed it because
        # it was safe under policy version X" is still important evidence.
        event = self.audit_log.write(request, decision)

        # Sequence 12: return one stable moderation result.
        #
        # Example status values:
        #   "allow", "review", "block", or "escalate"
        result = ModerationResult(
            content_id=request.content_id,
            status=decision.action,
            classification=classification,
            decision=decision,
            evidence_packet=evidence,
            review_item_id=review_item_id,
            audit_event_id=event.event_id,
        )
        self.results_by_content_id[request.content_id] = result
        return result

    def resolve_review(self, item_id: str, reviewer_id: str, outcome: str, notes: str = ""):
        """Resolve a review item with a human reviewer outcome."""

        # This delegates to ReviewQueue so the service remains the orchestration
        # layer, not the owner of review-item mutation details.
        return self.review_queue.resolve(item_id, reviewer_id, outcome, notes)

    def appeal(self, request: ModerationRequest, reason: str) -> AppealResult:
        """Sequence 13-18: create an appeal review item for prior content."""

        # Appeals reuse the prior classification and add an appeal-specific
        # reason code so reviewers can see the original decision context.
        #
        # Example:
        #   prior reason_codes = ["violence_blocked"]
        #   appeal reason_codes = ["violence_blocked", "appeal_requested"]
        prior = self.results_by_content_id[request.content_id]
        appeal_decision = PolicyDecision(
            action="appeal",
            reason_codes=[*prior.decision.reason_codes, "appeal_requested"],
            policy_version=prior.decision.policy_version,
        )
        # Appeal evidence stores the appeal reason as the excerpt and hashes the
        # original content.
        #
        # Example:
        #   reason = "This was quoted from a safety training article."
        #   excerpt = first 240 characters of that appeal reason
        evidence = EvidencePacket(
            packet_id=f"evidence_{uuid4().hex[:12]}",
            content_id=request.content_id,
            content_hash=hash_content(request.content),
            excerpt=reason[:240],
            classification=prior.classification,
            decision=appeal_decision,
        )
        # Sequence 14-15: appeals always enter the review queue.
        #
        # The status is appeal-specific so operators can separate first-pass
        # moderation review from user appeals.
        review_item = self.review_queue.add(evidence, status="appeal_pending")

        # Sequence 16-17: appeal creation is also audited.
        event = self.audit_log.write(request, appeal_decision)
        return AppealResult(
            content_id=request.content_id,
            status="appeal_pending",
            review_item_id=review_item.item_id,
            audit_event_id=event.event_id,
        )

    def _evidence(self, request: ModerationRequest, classification, decision: PolicyDecision) -> EvidencePacket:
        """Sequence 07a: build a review evidence packet for a decision."""

        # Evidence is the bridge between automated policy and human review.
        #
        # It stores:
        # - a content hash for stable identification,
        # - a short excerpt so reviewers have context,
        # - the classification and policy decision that caused review/block.
        #
        # Example:
        #   content = "medical diagnosis advice ..."
        #   excerpt = first 240 characters
        #   classification.category = "medical"
        #   decision.action = "review"
        return EvidencePacket(
            packet_id=f"evidence_{uuid4().hex[:12]}",
            content_id=request.content_id,
            content_hash=hash_content(request.content),
            excerpt=request.content[:240],
            classification=classification,
            decision=decision,
        )
