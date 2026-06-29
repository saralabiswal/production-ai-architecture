"""Typed contracts for the conflicting-source RAG lab."""
# Author: Sarala Biswal
# LinkedIn: https://www.linkedin.com/in/saralabiswal
# GitHub: https://github.com/saralabiswal


from __future__ import annotations

from dataclasses import dataclass, field


@dataclass(frozen=True)
class SourceDocument:
    """One source document that may agree or conflict with other sources."""

    document_id: str
    title: str
    authority: str
    updated_day: int
    text: str
    access_groups: set[str] = field(default_factory=set)


@dataclass(frozen=True)
class RagRequest:
    """Sequence 01: one user question with access context."""

    request_id: str
    tenant_id: str
    question: str
    user_groups: set[str]
    idempotency_key: str


@dataclass(frozen=True)
class EvidenceChunk:
    """Retrieved source evidence."""

    document: SourceDocument
    score: int
    claim: str


@dataclass(frozen=True)
class ConflictReport:
    """Conflict analysis over retrieved evidence."""

    has_conflict: bool
    claims: dict[str, list[str]]
    reason_codes: list[str]


@dataclass(frozen=True)
class RagResponse:
    """Stable response for answered, needs-review, no-answer, denied, and replayed requests."""

    request_id: str
    status: str
    answer: str
    citations: list[str]
    reason_codes: list[str]
    audit_event_id: str | None = None
    replayed: bool = False


@dataclass(frozen=True)
class AuditEvent:
    """Terminal evidence for conflict-aware RAG."""

    event_id: str
    request_id: str
    status: str
    citations: list[str]
    reason_codes: list[str]
