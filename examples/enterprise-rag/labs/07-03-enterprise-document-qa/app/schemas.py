"""Typed contracts for the Enterprise Document Q&A lab.

Learning comment format:
- Sequence XX: maps code to `docs/diagrams/enterprise-document-qa/code-calling-sequence.md`.
- Purpose: explains why the object exists in the document question-answering architecture.
- Gate N: marks an important production control decision.
"""
# Author: Sarala Biswal
# LinkedIn: https://www.linkedin.com/in/saralabiswal
# GitHub: https://github.com/saralabiswal


from __future__ import annotations

from dataclasses import asdict, dataclass, field
from typing import Any


@dataclass(frozen=True)
class EnterpriseDocument:
    """Source document before chunking.

    Purpose: keep business source metadata attached to the text before it enters
    retrieval. In production, this object usually comes from SharePoint,
    Confluence, file storage, a document-management system, or a records system.
    """

    doc_id: str
    title: str
    body: str

    # `acl_groups` means Access Control List groups. These are the enterprise
    # identity groups allowed to retrieve this document.
    acl_groups: list[str]

    # `source_uri` means source Uniform Resource Identifier. It points back to
    # the original document location so citations and audits are traceable.
    source_uri: str

    # Integer timestamp keeps tests simple. Production systems usually use an
    # ISO 8601 timestamp or database timestamp.
    updated_at: int

    # Classification is separate from Access Control List groups. Example:
    # a user may belong to `engineering`, but still not be cleared for
    # `restricted` documents.
    classification: str = "internal"

    # Metadata supports filters such as department, region, product, or policy
    # type. `default_factory=dict` creates a new dictionary for each document.
    metadata: dict[str, str] = field(default_factory=dict)


@dataclass(frozen=True)
class DocumentChunk:
    """Retrievable fragment of a source document.

    Purpose: retrieval works on chunks because full enterprise documents can be
    too large and noisy. Source controls are copied from the parent document so
    every chunk keeps its permissions, classification, freshness, and citation
    pointer.
    """

    chunk_id: str
    doc_id: str
    title: str
    text: str
    acl_groups: list[str]
    source_uri: str
    updated_at: int
    classification: str
    metadata: dict[str, str]
    tokens: set[str]


@dataclass(frozen=True)
class UserContext:
    """Enterprise identity context attached to one question."""

    user_id: str
    tenant_id: str

    # `groups` are resolved from the enterprise identity provider. The request
    # should not invent these from user-provided text.
    groups: list[str]

    # The lab keeps document classification simple. A normal employee can read
    # public and internal material. A restricted user can also read restricted
    # material.
    allowed_classifications: list[str] = field(default_factory=lambda: ["public", "internal"])


@dataclass(frozen=True)
class DocumentQuestion:
    """Sequence 01: typed request submitted to the document Q&A service."""

    request_id: str
    question: str
    user: UserContext
    idempotency_key: str
    filters: dict[str, str] = field(default_factory=dict)
    top_k: int = 3

    # When set, evidence older than this value is treated as stale and routed to
    # review. This teaches freshness control without a real time service.
    min_updated_at: int = 0


@dataclass(frozen=True)
class PolicyDecision:
    """Allow or deny decision with stable reason codes."""

    allowed: bool
    reason_codes: list[str] = field(default_factory=list)


@dataclass(frozen=True)
class RetrievalHit:
    """Scored chunk returned by retrieval."""

    chunk: DocumentChunk
    score: float


@dataclass(frozen=True)
class Citation:
    """Source evidence returned with a document answer."""

    doc_id: str
    chunk_id: str
    title: str
    source_uri: str
    updated_at: int
    quote: str


@dataclass(frozen=True)
class DocumentAnswer:
    """Stable terminal response for every document Q&A path."""

    status: str
    answer: str
    citations: list[Citation]
    retrieved_chunk_ids: list[str]
    reason_codes: list[str] = field(default_factory=list)
    denied_chunk_count: int = 0
    stale_chunk_ids: list[str] = field(default_factory=list)
    conflict_detected: bool = False
    replayed: bool = False

    def to_dict(self) -> dict[str, Any]:
        """Convert nested dataclasses to plain dictionaries for APIs or logs."""

        return asdict(self)


@dataclass(frozen=True)
class AuditEvent:
    """Small audit event for the learning lab."""

    request_id: str
    tenant_id: str
    user_id: str
    status: str
    reason_codes: list[str]
    retrieved_chunk_ids: list[str]
    denied_chunk_count: int
