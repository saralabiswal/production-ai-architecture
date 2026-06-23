"""Reference-only production hardening sketch for Governance Moderation.

This file turns `PRODUCTION_HARDENING.md` into code-shaped contracts. It is not
imported by the minimum viable product (MVP). Use it to see how production
moderation systems structure classifiers, policies, reviewer operations,
audit/privacy, appeals, and evaluation.
"""
# Author: Sarala Biswal
# LinkedIn: https://www.linkedin.com/in/saralabiswal
# GitHub: https://github.com/saralabiswal


from __future__ import annotations

from dataclasses import dataclass
from typing import Any, Literal, Protocol


Severity = Literal["low", "medium", "high", "critical"]
PolicyAction = Literal["allow", "review", "block", "escalate", "appeal"]
ContentType = Literal["text", "image", "audio", "video"]


@dataclass(frozen=True)
class ModerationRequestContext:
    """Production request context beyond the raw content.

    Example:
    - jurisdiction: "US-CA"
    - product: "community_forum"
    - user_age_group: "adult"
    - channel: "post"

    Policy often depends on where content is shown, who posted it, and which
    rules apply in that jurisdiction.
    """

    content_id: str
    content_ref: str
    user_id: str
    jurisdiction: str
    product: str
    user_age_group: str
    customer_tier: str
    channel: str
    content_type: ContentType
    owner_group: str | None
    source_context_refs: list[str]


@dataclass(frozen=True)
class ClassifierVersion:
    """Versioned calibrated classifier metadata.

    Production purpose:
    - link each moderation decision to a model card,
    - know which locales and content types are supported,
    - connect the deployed classifier to an evaluation report.
    """

    classifier_id: str
    version: str
    model_card_uri: str
    evaluation_report_uri: str
    calibrated_at: str
    supported_locales: set[str]
    supported_content_types: set[ContentType]


@dataclass(frozen=True)
class ModerationSignal:
    """Classifier output rich enough for evidence and analytics.

    Example:
    - category: "self_harm"
    - severity: "critical"
    - confidence: 0.97
    - matched_terms: ["harm myself"]
    """

    category: str
    severity: Severity
    confidence: float
    locale: str
    channel: str
    content_type: ContentType
    matched_terms: list[str]
    classifier_version: str


class CalibratedClassifier(Protocol):
    """Production classifier boundary."""

    def classify(self, content_ref: str, context: ModerationRequestContext) -> ModerationSignal:
        """Classify text/image/audio/video content and return calibrated signal."""

        ...


class MultimodalClassifierRouter(Protocol):
    """Routes requests to the right classifier for the content type."""

    def classifier_for(self, content_type: ContentType, locale: str) -> CalibratedClassifier:
        """Return a classifier that supports the content type and locale."""

        ...


@dataclass(frozen=True)
class VersionedPolicyRule:
    """Approved policy rule with stable reason codes.

    Example:
    - jurisdiction: "US-CA"
    - product: "community_forum"
    - action: "review"
    - reason_code: "medical_review_required"
    """

    policy_id: str
    version: str
    jurisdiction: str
    product: str
    user_age_group: str
    customer_tier: str
    data_classification: str
    action: PolicyAction
    reason_code: str
    retention_policy: str


@dataclass(frozen=True)
class PolicyBundle:
    """Signed or reviewed moderation policy bundle."""

    version: str
    rules: list[VersionedPolicyRule]
    approved_by: str
    rollback_version: str | None


class ModerationPolicyEngine(Protocol):
    """Versioned policy engine for action selection."""

    def decide(self, signal: ModerationSignal, context: ModerationRequestContext) -> dict[str, Any]:
        """Return action, reason codes, retention policy, and policy version."""

        ...


@dataclass(frozen=True)
class EvidenceReference:
    """Minimized encrypted evidence packet reference.

    Evidence should contain enough context for review, but it should not become
    a second ungoverned copy of the user content.
    """

    evidence_id: str
    content_hash: str
    encrypted_excerpt_ref: str
    matched_terms: list[str]
    classifier_confidence: float
    prior_history_refs: list[str]
    source_context_refs: list[str]


class EvidenceStore(Protocol):
    """Encrypted evidence storage with retention/redaction controls."""

    def write(self, evidence: EvidenceReference, retention_policy: str) -> str:
        """Persist minimized evidence and return evidence ID."""

        ...

    def redact(self, evidence_id: str, reason: str) -> None:
        """Support privacy deletion/redaction workflows."""

        ...


@dataclass(frozen=True)
class ReviewerQueueItem:
    """Reviewer work item with assignment and escalation data.

    The review_deadline is the service-level agreement (SLA) deadline for human
    review. Critical items should get a shorter deadline and higher priority.
    """

    item_id: str
    priority: int
    assigned_reviewer_id: str | None
    review_deadline: str
    status: str
    evidence_id: str
    conflict_of_interest_group: str | None


class ReviewerOperations(Protocol):
    """Human review queue with quality and conflict controls."""

    def enqueue(self, item: ReviewerQueueItem) -> str:
        """Create review/escalation/appeal work."""

        ...

    def assign_next(self, reviewer_id: str) -> ReviewerQueueItem | None:
        """Assign work while enforcing conflict-of-interest rules."""

        ...

    def sample_for_quality(self, reviewer_id: str, percentage: float) -> list[str]:
        """Select reviewed items for calibration/quality sampling."""

        ...


@dataclass(frozen=True)
class AppealRequest:
    """Appeal request that must be separated from the original review path."""

    content_id: str
    appellant_user_id: str
    appeal_reason: str
    original_decision_id: str


class AppealPolicy(Protocol):
    """Rules for appeal eligibility and reviewer separation."""

    def eligible(self, appeal: AppealRequest) -> bool:
        """Return whether this decision can be appealed."""

        ...

    def excluded_reviewer_ids(self, appeal: AppealRequest) -> set[str]:
        """Return reviewers who must not handle the appeal."""

        ...


class AppendOnlyAuditStore(Protocol):
    """Durable audit storage for moderation decisions."""

    def append(self, event: dict[str, Any]) -> str:
        """Persist action, hashes, reason codes, actor, and policy version."""

        ...


class PrivacyWorkflow(Protocol):
    """Retention, redaction, and deletion workflow for moderation evidence."""

    def apply_retention(self, evidence_id: str, retention_policy: str) -> None:
        """Attach retention policy to evidence and audit records."""

        ...

    def delete_or_redact(self, content_id: str, reason: str) -> None:
        """Apply privacy deletion/redaction across evidence and audit stores."""

        ...


@dataclass(frozen=True)
class ModerationQualityMetrics:
    """Classifier and reviewer quality metrics."""

    precision: float
    recall: float
    reviewer_agreement: float
    escalation_correctness: float
    appeal_overturn_rate: float
    false_positive_rate_by_segment: dict[str, float]
    false_negative_rate_by_segment: dict[str, float]


class ModerationRegressionGate(Protocol):
    """Policy/classifier release gate."""

    def evaluate(self, candidate_metrics: ModerationQualityMetrics) -> dict[str, Any]:
        """Block deployment when precision/recall or appeal metrics regress."""

        ...


class ConservativeModerationGate:
    """Concrete example release gate for a classifier or policy change."""

    def evaluate(self, candidate_metrics: ModerationQualityMetrics) -> dict[str, Any]:
        reason_codes: list[str] = []
        if candidate_metrics.recall < 0.95:
            reason_codes.append("recall_below_threshold")
        if candidate_metrics.reviewer_agreement < 0.85:
            reason_codes.append("reviewer_agreement_below_threshold")
        if candidate_metrics.appeal_overturn_rate > 0.10:
            reason_codes.append("appeal_overturn_rate_too_high")
        return {"passed": not reason_codes, "reason_codes": reason_codes}


# Reference call flow:
#
# def moderate_production_content(request: ModerationRequestContext):
#     # 1. Choose a calibrated classifier for this content type and locale.
#     #    Example: image content routes to an image moderation model, not the
#     #    text classifier used by the MVP.
#     classifier = classifier_router.classifier_for(request.content_type, locale="en-US")
#     signal = classifier.classify(request.content_ref, request)
#
#     # 2. Evaluate versioned policy using business context.
#     #    Same signal can map to different actions by jurisdiction/product/user age.
#     decision = moderation_policy_engine.decide(signal, request)
#
#     # 3. Create minimized evidence for review, block, or escalation actions.
#     evidence_id = None
#     if decision["action"] in {"review", "block", "escalate"}:
#         evidence_id = evidence_store.write(
#             EvidenceReference(
#                 evidence_id=request.content_id,
#                 content_hash=hash_content_ref(request.content_ref),
#                 encrypted_excerpt_ref=encrypted_excerpt_store.write_minimized_excerpt(request.content_ref),
#                 matched_terms=signal.matched_terms,
#                 classifier_confidence=signal.confidence,
#                 prior_history_refs=history_store.lookup_refs(request.user_id),
#                 source_context_refs=request.source_context_refs,
#             ),
#             retention_policy=decision["retention_policy"],
#         )
#         privacy_workflow.apply_retention(evidence_id, decision["retention_policy"])
#
#     # 4. Queue human review only when the policy action requires it.
#     review_id = None
#     if decision["action"] in {"review", "escalate"}:
#         review_id = reviewer_operations.enqueue(
#             ReviewerQueueItem(
#                 item_id=request.content_id,
#                 priority=priority_from_signal(signal),
#                 assigned_reviewer_id=None,
#                 review_deadline=compute_review_deadline(signal),
#                 status=decision["action"],
#                 evidence_id=evidence_id,
#                 conflict_of_interest_group=request.owner_group,
#             )
#         )
#
#     # 5. Append audit event for every decision, including allow.
#     audit_id = audit_store.append(
#         {
#             "content_id": request.content_id,
#             "action": decision["action"],
#             "reason_codes": decision["reason_codes"],
#             "classifier_version": signal.classifier_version,
#             "policy_version": decision["policy_version"],
#             "evidence_id": evidence_id,
#             "review_id": review_id,
#         }
#     )
#     return moderation_result(decision, evidence_id, review_id, audit_id)
#
#
# def create_appeal(appeal: AppealRequest):
#     # Appeals should not go back to the same reviewer who made the original
#     # decision. This protects review quality and user trust.
#     if not appeal_policy.eligible(appeal):
#         return deny_appeal(["appeal_not_eligible"])
#     excluded_reviewers = appeal_policy.excluded_reviewer_ids(appeal)
#     review_id = reviewer_operations.enqueue(
#         ReviewerQueueItem(
#             item_id=f"appeal_{appeal.content_id}",
#             priority=priority_for_appeal(appeal),
#             assigned_reviewer_id=None,
#             review_deadline=compute_appeal_deadline(),
#             status="appeal_pending",
#             evidence_id=appeal.original_decision_id,
#             conflict_of_interest_group=",".join(sorted(excluded_reviewers)) or None,
#         )
#     )
#     return appeal_created(review_id)
#
#
# def release_new_classifier(candidate_metrics: ModerationQualityMetrics):
#     gate = moderation_regression_gate.evaluate(candidate_metrics)
#     if not gate["passed"]:
#         return block_release(gate["reason_codes"])
#     return approve_release()
