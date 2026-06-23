"""Typed contracts for the live streaming moderation lab."""
# Author: Sarala Biswal
# LinkedIn: https://www.linkedin.com/in/saralabiswal
# GitHub: https://github.com/saralabiswal


from __future__ import annotations

from dataclasses import dataclass, field


@dataclass(frozen=True)
class StreamSegment:
    """Sequence 01: one live stream segment to moderate.

    A segment can include transcript text, frame labels, or both. Frame labels
    stand in for computer-vision model output so the lab remains dependency-free.
    """

    segment_id: str
    stream_id: str
    creator_id: str
    channel: str
    timestamp_ms: int
    text: str
    frame_labels: list[str] = field(default_factory=list)
    idempotency_key: str = ""


@dataclass(frozen=True)
class ModerationSignal:
    """Safety signal detected from text or video frames."""

    category: str
    severity: str
    source: str


@dataclass(frozen=True)
class ModerationDecision:
    """Policy action for one live stream segment."""

    action: str
    reason_codes: list[str]
    policy_version: str = "live-moderation-v1"


@dataclass(frozen=True)
class ReviewPacket:
    """Human-review packet for risky stream segments."""

    review_id: str
    stream_id: str
    segment_id: str
    reason_codes: list[str]


@dataclass(frozen=True)
class ModerationResult:
    """Final response for a live stream segment."""

    stream_id: str
    segment_id: str
    action: str
    signals: list[ModerationSignal]
    reason_codes: list[str]
    review_id: str | None = None
    audit_event_id: str | None = None
    creator_strikes: int = 0
    replayed: bool = False


@dataclass(frozen=True)
class AuditEvent:
    """Audit event for a live stream moderation action."""

    event_id: str
    stream_id: str
    segment_id: str
    action: str
    reason_codes: list[str]
