"""Typed contracts for the real-time transcription lab."""
# Author: Sarala Biswal
# LinkedIn: https://www.linkedin.com/in/saralabiswal
# GitHub: https://github.com/saralabiswal


from __future__ import annotations

from dataclasses import dataclass, field


@dataclass(frozen=True)
class StreamStartRequest:
    """Sequence 01: request to open a transcription stream."""

    request_id: str
    tenant_id: str
    stream_id: str
    user_id: str
    locale: str
    idempotency_key: str


@dataclass(frozen=True)
class AudioChunk:
    """One ordered audio chunk.

    `text` stands in for decoded audio in this teaching lab. `processing_latency_ms`
    represents the time spent before the chunk reached the transcriber.
    """

    chunk_id: str
    stream_id: str
    sequence: int
    text: str
    is_final: bool
    processing_latency_ms: int
    idempotency_key: str


@dataclass
class StreamSession:
    """Mutable stream state held while audio chunks arrive."""

    stream_id: str
    tenant_id: str
    locale: str
    chunks: list[str] = field(default_factory=list)
    last_sequence: int = 0
    degraded: bool = False
    active: bool = True


@dataclass(frozen=True)
class TranscriptEvent:
    """Response event returned for stream admission and chunk processing."""

    stream_id: str
    event_type: str
    status: str
    transcript: str
    sequence: int
    reason_codes: list[str]
    audit_event_id: str | None = None
    replayed: bool = False


@dataclass(frozen=True)
class AuditEvent:
    """Audit event for stream admission, transcript, and rejection outcomes."""

    event_id: str
    stream_id: str
    event_type: str
    status: str
    reason_codes: list[str]
