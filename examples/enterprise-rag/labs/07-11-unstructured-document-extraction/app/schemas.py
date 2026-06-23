"""Typed contracts for the Unstructured Document Extraction lab.

Comment format:
- Sequence XX: maps code to `docs/diagrams/unstructured-document-extraction/code-calling-sequence.md`.
- Gate N: marks an extraction-control decision point.
- Purpose: explains why the object exists in the architecture.
"""
# Author: Sarala Biswal
# LinkedIn: https://www.linkedin.com/in/saralabiswal
# GitHub: https://github.com/saralabiswal


from __future__ import annotations

from dataclasses import dataclass, field


@dataclass(frozen=True)
class SourceDocument:
    """Sequence 01: one source file after it is fetched from a repository.

    Purpose: production systems usually receive files from object storage,
    email, upload portals, enterprise drives, or partner feeds. The lab stores
    already-readable text and optional Optical Character Recognition text in
    metadata so the pipeline stays dependency-light.
    """

    doc_id: str
    title: str
    source_uri: str
    content_type: str
    raw_text: str
    acl_groups: list[str]
    classification: str = "internal"
    metadata: dict[str, str] = field(default_factory=dict)


@dataclass(frozen=True)
class ExtractionRequest:
    """Sequence 02: request to extract structured data from one document."""

    request_id: str
    document: SourceDocument
    target_schema: str
    requester_groups: list[str]
    allowed_classifications: list[str]
    idempotency_key: str
    min_confidence: float = 0.75


@dataclass(frozen=True)
class ParsedDocument:
    """Normalized text returned by the parsing boundary."""

    doc_id: str
    text: str
    extraction_mode: str


@dataclass(frozen=True)
class DocumentType:
    """Detected document type and confidence."""

    name: str
    confidence: float
    reason_codes: list[str] = field(default_factory=list)


@dataclass(frozen=True)
class ExtractedField:
    """One extracted structured value with evidence."""

    name: str
    value: str
    confidence: float
    evidence: str


@dataclass(frozen=True)
class ValidationResult:
    """Schema validation output after extraction."""

    valid: bool
    reason_codes: list[str] = field(default_factory=list)


@dataclass(frozen=True)
class ReviewPacket:
    """Limited evidence packet for a human extraction reviewer."""

    packet_id: str
    doc_id: str
    target_schema: str
    extracted_fields: list[ExtractedField]
    reason_codes: list[str]


@dataclass(frozen=True)
class ExtractionResult:
    """Stable response shape for extracted, review, denied, and replayed runs."""

    request_id: str
    status: str
    document_type: DocumentType | None
    fields: list[ExtractedField]
    reason_codes: list[str] = field(default_factory=list)
    review_packet_id: str | None = None
    audit_event_id: str | None = None
    replayed: bool = False


@dataclass(frozen=True)
class AuditEvent:
    """Sequence 13: terminal extraction evidence."""

    event_id: str
    request_id: str
    doc_id: str
    status: str
    target_schema: str
    field_names: list[str]
    reason_codes: list[str]
