"""Typed contracts for the Conversational AI Memory lab."""
# Author: Sarala Biswal
# LinkedIn: https://www.linkedin.com/in/saralabiswal
# GitHub: https://github.com/saralabiswal


from __future__ import annotations

from dataclasses import dataclass, field


@dataclass(frozen=True)
class MemoryRequest:
    """Sequence 01: one conversational turn with memory controls."""

    request_id: str
    user_id: str
    session_id: str
    message: str
    idempotency_key: str
    consent_flags: list[str] = field(default_factory=list)
    delete_memory: bool = False


@dataclass(frozen=True)
class MemoryRecord:
    """One durable memory item."""

    memory_id: str
    user_id: str
    text: str
    category: str
    source_request_id: str


@dataclass(frozen=True)
class ConversationTurn:
    """Ephemeral session message."""

    role: str
    text: str


@dataclass(frozen=True)
class MemoryDecision:
    """Decision about whether to store new durable memory."""

    should_store: bool
    category: str | None
    text: str | None
    reason_codes: list[str]


@dataclass(frozen=True)
class MemoryResponse:
    """Stable response for completed, denied, deleted, and replayed turns."""

    request_id: str
    status: str
    answer: str
    recalled_memory_ids: list[str]
    stored_memory_id: str | None
    reason_codes: list[str] = field(default_factory=list)
    audit_event_id: str | None = None
    replayed: bool = False


@dataclass(frozen=True)
class AuditEvent:
    """Sequence 11: terminal memory event evidence."""

    event_id: str
    request_id: str
    user_id: str
    status: str
    recalled_memory_ids: list[str]
    stored_memory_id: str | None
    reason_codes: list[str]
