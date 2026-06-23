"""Typed contracts for the meeting summarizer lab."""
# Author: Sarala Biswal
# LinkedIn: https://www.linkedin.com/in/saralabiswal
# GitHub: https://github.com/saralabiswal


from __future__ import annotations

from dataclasses import dataclass, field


@dataclass(frozen=True)
class MeetingTranscript:
    """Transcript and access metadata for one meeting."""

    meeting_id: str
    tenant_id: str
    title: str
    transcript: str
    owner_groups: set[str] = field(default_factory=set)


@dataclass(frozen=True)
class SummarizeRequest:
    """Sequence 01: one summarization job."""

    request_id: str
    tenant_id: str
    meeting: MeetingTranscript
    requester_groups: set[str]
    priority: str
    idempotency_key: str


@dataclass(frozen=True)
class TranscriptChunk:
    """One chunk of transcript text."""

    chunk_id: str
    text: str


@dataclass(frozen=True)
class ActionItem:
    """Action item extracted from the meeting."""

    owner: str
    task: str


@dataclass(frozen=True)
class SummaryResponse:
    """Stable response for completed, denied, queued, and replayed jobs."""

    request_id: str
    status: str
    summary: str
    action_items: list[ActionItem]
    chunk_count: int
    reason_codes: list[str]
    audit_event_id: str | None = None
    replayed: bool = False


@dataclass(frozen=True)
class AuditEvent:
    """Terminal evidence for summarization jobs."""

    event_id: str
    request_id: str
    meeting_id: str
    status: str
    reason_codes: list[str]
