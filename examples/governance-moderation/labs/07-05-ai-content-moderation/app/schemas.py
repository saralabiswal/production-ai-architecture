"""Typed contracts for the AI Content Moderation lab.

Learning comment format:
- Sequence XX: maps code to `docs/diagrams/ai-content-moderation/code-calling-sequence.md`.
- Purpose: explains why the object exists in the moderation architecture.
- Gate N: marks an important safety or governance decision.
"""
# Author: Sarala Biswal
# LinkedIn: https://www.linkedin.com/in/saralabiswal
# GitHub: https://github.com/saralabiswal


from __future__ import annotations

from dataclasses import asdict, dataclass, field
from typing import Any, Literal


Severity = Literal["low", "medium", "high", "critical"]
Action = Literal["allow", "review", "block", "escalate"]


@dataclass(frozen=True)
class ContentModerationRequest:
    """Sequence 01: content submitted for moderation."""

    tenant_id: str
    user_id: str
    content_id: str
    content: str
    channel: str
    idempotency_key: str = "default"
    metadata: dict[str, str] = field(default_factory=dict)


@dataclass(frozen=True)
class ModerationSignal:
    """One classifier signal found in submitted content."""

    category: str
    severity: Severity
    matched_terms: list[str]
    score: float


@dataclass(frozen=True)
class ModerationDecision:
    """Policy action chosen from moderation signals and channel rules."""

    action: Action
    reason_codes: list[str]
    policy_version: str = "content-moderation-v1"


@dataclass(frozen=True)
class EvidencePacket:
    """Limited evidence for reviewers and audit."""

    content_id: str
    content_hash: str
    excerpt: str
    signals: list[ModerationSignal]
    decision: ModerationDecision


@dataclass
class ReviewItem:
    """Mutable review queue item."""

    item_id: str
    content_id: str
    status: str
    evidence: EvidencePacket
    reviewer_id: str | None = None
    outcome: str | None = None
    notes: str | None = None


@dataclass(frozen=True)
class AuditEvent:
    """Terminal moderation audit event."""

    event_id: str
    tenant_id: str
    user_id: str
    content_id: str
    action: str
    reason_codes: list[str]
    content_hash: str


@dataclass(frozen=True)
class ModerationResult:
    """Stable response for every moderation path."""

    content_id: str
    status: str
    decision: ModerationDecision
    signals: list[ModerationSignal]
    evidence_packet: EvidencePacket | None
    review_item_id: str | None
    audit_event_id: str
    user_strikes: int
    replayed: bool = False

    def to_dict(self) -> dict[str, Any]:
        """Convert nested dataclasses to plain dictionaries."""

        return asdict(self)


@dataclass(frozen=True)
class AppealResult:
    """Stable response for appeal creation."""

    content_id: str
    status: str
    review_item_id: str
    audit_event_id: str
