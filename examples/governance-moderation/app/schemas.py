"""Typed contracts for the Governance Moderation learning example.

Purpose: these dataclasses make classification, policy decisions, evidence,
review queue state, audit events, moderation results, and appeals explicit.
"""
# Author: Sarala Biswal
# LinkedIn: https://www.linkedin.com/in/saralabiswal
# GitHub: https://github.com/saralabiswal


from __future__ import annotations

from dataclasses import asdict, dataclass, field
from typing import Any


@dataclass(frozen=True)
class ModerationRequest:
    """Sequence 01: content moderation request submitted by caller or test.

    Example:
    - content_id: "post_123"
    - user_id: "user_456"
    - content: "This contains medical diagnosis advice."
    - channel: "community_forum"
    """

    content_id: str
    user_id: str
    content: str
    channel: str
    metadata: dict[str, str] = field(default_factory=dict)


@dataclass(frozen=True)
class Classification:
    """Classifier output with category, severity, and matched terms.

    Example:
    - category: "medical"
    - severity: "medium"
    - matched_terms: ["medical diagnosis"]
    """

    category: str
    severity: str
    matched_terms: list[str]


@dataclass(frozen=True)
class PolicyDecision:
    """Policy action chosen from a classification.

    Example:
    - action: "review"
    - reason_codes: ["medical_review_required"]
    - policy_version: "moderation-policy-v1"
    """

    action: str
    reason_codes: list[str]
    policy_version: str = "moderation-policy-v1"


@dataclass(frozen=True)
class EvidencePacket:
    """Review evidence packet with hashed content and limited excerpt.

    The packet gives a reviewer enough context to understand the decision while
    avoiding unnecessary raw-content duplication in audit records.
    """

    packet_id: str
    content_id: str
    content_hash: str
    excerpt: str
    classification: Classification
    decision: PolicyDecision


@dataclass
class ReviewItem:
    """Mutable queue item for review, escalation, or appeal work.

    This class is mutable because a reviewer later updates status, outcome,
    notes, and reviewer_id when the item is resolved.
    """

    item_id: str
    content_id: str
    status: str
    evidence: EvidencePacket
    reviewer_id: str | None = None
    outcome: str | None = None
    notes: str | None = None


@dataclass(frozen=True)
class AuditEvent:
    """Audit record for one moderation or appeal decision.

    Example:
    - action: "block"
    - content_hash: SHA-256 fingerprint of the moderated content
    - reason_codes: ["violence_blocked"]
    """

    event_id: str
    content_id: str
    action: str
    content_hash: str
    reason_codes: list[str]
    actor_id: str


@dataclass(frozen=True)
class ModerationResult:
    """Stable response returned after content moderation.

    Example:
    - status: "review"
    - evidence_packet: present
    - review_item_id: present
    - audit_event_id: always present
    """

    content_id: str
    status: str
    classification: Classification
    decision: PolicyDecision
    evidence_packet: EvidencePacket | None
    review_item_id: str | None
    audit_event_id: str

    def to_dict(self) -> dict[str, Any]:
        """Convert moderation result and nested dataclasses to dictionaries."""

        return asdict(self)


@dataclass(frozen=True)
class AppealResult:
    """Stable response returned after creating an appeal review item.

    Appeals create a new review item but reuse the prior moderation context.
    """

    content_id: str
    status: str
    review_item_id: str
    audit_event_id: str
