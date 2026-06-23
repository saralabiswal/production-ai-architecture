"""Typed contracts for the Legal Document Review lab.

This lab supports legal review. It does not provide legal advice or final
approval without human counsel.
"""
# Author: Sarala Biswal
# LinkedIn: https://www.linkedin.com/in/saralabiswal
# GitHub: https://github.com/saralabiswal


from __future__ import annotations

from dataclasses import dataclass, field


@dataclass(frozen=True)
class LegalDocument:
    """Sequence 01: one legal document submitted for review."""

    doc_id: str
    title: str
    body: str
    jurisdiction: str
    contract_type: str
    acl_groups: list[str]
    classification: str = "restricted"


@dataclass(frozen=True)
class LegalReviewRequest:
    """Sequence 02: request to review a legal document."""

    request_id: str
    document: LegalDocument
    requester_groups: list[str]
    allowed_classifications: list[str]
    idempotency_key: str
    require_counsel_review: bool = True


@dataclass(frozen=True)
class Clause:
    """One extracted clause with evidence."""

    clause_type: str
    text: str
    confidence: float


@dataclass(frozen=True)
class PlaybookRule:
    """Approved legal playbook rule used for review support."""

    rule_id: str
    clause_type: str
    guidance: str
    risk_terms: list[str]


@dataclass(frozen=True)
class RiskFinding:
    """One legal-review risk signal."""

    severity: str
    code: str
    message: str
    clause_type: str


@dataclass(frozen=True)
class ReviewPacket:
    """Limited evidence packet for counsel review."""

    packet_id: str
    doc_id: str
    findings: list[RiskFinding]
    clause_types: list[str]


@dataclass(frozen=True)
class LegalReviewResult:
    """Stable response for review, denied, completed, and replayed paths."""

    request_id: str
    status: str
    clauses: list[Clause]
    findings: list[RiskFinding]
    citations: list[str]
    reason_codes: list[str] = field(default_factory=list)
    review_packet_id: str | None = None
    audit_event_id: str | None = None
    replayed: bool = False


@dataclass(frozen=True)
class AuditEvent:
    """Sequence 12: terminal review evidence."""

    event_id: str
    request_id: str
    doc_id: str
    status: str
    finding_codes: list[str]
    reason_codes: list[str]
