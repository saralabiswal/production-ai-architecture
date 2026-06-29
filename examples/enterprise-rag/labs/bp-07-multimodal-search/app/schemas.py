"""Typed contracts for the Multi-modal Search lab.

Comment format used in this lab:

- Sequence XX: maps code to the diagram in
  `docs/diagrams/multimodal-search/code-calling-sequence.md`.
- Purpose: explains why the object exists in a production search architecture.
"""
# Author: Sarala Biswal
# LinkedIn: https://www.linkedin.com/in/saralabiswal
# GitHub: https://github.com/saralabiswal


from __future__ import annotations

from dataclasses import field, dataclass


@dataclass(frozen=True)
class UserContext:
    """Sequence 01: identity and authorization context for one search request.

    Purpose: multi-modal search must not retrieve images, videos, audio, or text
    from repositories the user cannot access. The index needs the user's tenant,
    Access Control List groups, and allowed data classifications before it can
    safely return results.
    """

    user_id: str
    tenant_id: str
    groups: list[str]
    allowed_classifications: list[str]


@dataclass(frozen=True)
class SearchAsset:
    """Sequence 02: one searchable asset from an enterprise content system.

    Purpose: a production system would store separate embeddings for title,
    body text, image labels, optical character recognition text, and audio/video
    transcript. The lab keeps those signals as strings and lists so the behavior
    stays readable and deterministic.
    """

    asset_id: str
    title: str
    modality: str
    source_uri: str
    updated_at: int
    acl_groups: list[str]
    classification: str = "internal"
    text: str = ""
    visual_labels: list[str] = field(default_factory=list)
    ocr_text: str = ""
    transcript: str = ""
    metadata: dict[str, str] = field(default_factory=dict)


@dataclass(frozen=True)
class SearchQuery:
    """Sequence 03: normalized query contract used by the search service.

    Purpose: callers ask for an information need, target modalities, optional
    metadata filters, and a result count. They do not ask the implementation to
    scan every repository or bypass policy.
    """

    request_id: str
    query: str
    user: UserContext
    idempotency_key: str
    modalities: list[str] = field(default_factory=lambda: ["text", "image", "audio", "video"])
    filters: dict[str, str] = field(default_factory=dict)
    top_k: int = 5
    min_score: float = 1.0


@dataclass(frozen=True)
class SearchHit:
    """One ranked, access-approved search result."""

    asset_id: str
    title: str
    modality: str
    source_uri: str
    updated_at: int
    score: float
    matched_fields: list[str]
    reason_codes: list[str]
    snippet: str


@dataclass(frozen=True)
class SearchResponse:
    """Stable response shape for answered, denied, empty, and replayed searches."""

    status: str
    hits: list[SearchHit]
    reason_codes: list[str] = field(default_factory=list)
    denied_asset_count: int = 0
    replayed: bool = False


@dataclass(frozen=True)
class AuditEvent:
    """Sequence 11: terminal search evidence written after every request."""

    request_id: str
    tenant_id: str
    user_id: str
    status: str
    returned_asset_ids: list[str]
    reason_codes: list[str]
    denied_asset_count: int
