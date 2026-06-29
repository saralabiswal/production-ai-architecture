"""Typed contracts for the financial document processing lab."""
# Author: Sarala Biswal
# LinkedIn: https://www.linkedin.com/in/saralabiswal
# GitHub: https://github.com/saralabiswal


from __future__ import annotations

from dataclasses import dataclass, field


@dataclass(frozen=True)
class FinancialDocument:
    """One financial document submitted for processing."""

    document_id: str
    tenant_id: str
    source_uri: str
    text: str
    classification: str
    access_groups: set[str] = field(default_factory=set)


@dataclass(frozen=True)
class ProcessingRequest:
    """Sequence 01: one document processing request."""

    request_id: str
    tenant_id: str
    document: FinancialDocument
    requester_groups: set[str]
    idempotency_key: str


@dataclass(frozen=True)
class ExtractedField:
    """One extracted financial field."""

    name: str
    value: str
    confidence: float


@dataclass(frozen=True)
class ReviewPacket:
    """Human-review packet for risky or invalid extraction."""

    review_id: str
    document_id: str
    reason_codes: list[str]


@dataclass(frozen=True)
class ProcessingResponse:
    """Stable response for completed, review, denied, and replayed jobs."""

    request_id: str
    status: str
    document_type: str | None
    fields: list[ExtractedField]
    review_id: str | None
    reason_codes: list[str]
    audit_event_id: str | None = None
    replayed: bool = False


@dataclass(frozen=True)
class AuditEvent:
    """Terminal evidence for financial document processing."""

    event_id: str
    request_id: str
    document_id: str
    status: str
    reason_codes: list[str]
