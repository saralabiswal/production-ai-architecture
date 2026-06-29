"""Typed contracts for the voice assistant lab."""
# Author: Sarala Biswal
# LinkedIn: https://www.linkedin.com/in/saralabiswal
# GitHub: https://github.com/saralabiswal


from __future__ import annotations

from dataclasses import dataclass


@dataclass(frozen=True)
class VoiceTurnRequest:
    """Sequence 01: one user turn in a voice session.

    `audio_text` stands in for raw audio so the lab stays runnable without a
    microphone, streaming server, or cloud speech provider.
    """

    request_id: str
    session_id: str
    user_id: str
    audio_text: str
    locale: str
    idempotency_key: str


@dataclass(frozen=True)
class Transcript:
    """Output from Automatic Speech Recognition, also known as speech-to-text."""

    text: str
    confidence: float
    locale: str


@dataclass(frozen=True)
class Intent:
    """Normalized user intent extracted from the transcript."""

    name: str
    slots: dict[str, str]
    confidence: float


@dataclass(frozen=True)
class ToolResult:
    """Structured result from a bounded assistant tool."""

    tool_name: str
    text: str
    success: bool


@dataclass(frozen=True)
class VoiceTurnResponse:
    """Final response returned to a voice client."""

    request_id: str
    session_id: str
    status: str
    transcript: str
    intent_name: str
    response_text: str
    audio_uri: str | None
    reason_codes: list[str]
    audit_event_id: str | None = None
    replayed: bool = False


@dataclass(frozen=True)
class AuditEvent:
    """Trace evidence for a voice assistant turn."""

    event_id: str
    request_id: str
    session_id: str
    status: str
    intent_name: str
    reason_codes: list[str]
