"""Typed contracts for the Enterprise Retrieval-Augmented Generation example.

Purpose: these dataclasses make ingestion, retrieval, citations, permission
filtering, and answer shaping explicit and easy to inspect.
"""
# Author: Sarala Biswal
# LinkedIn: https://www.linkedin.com/in/saralabiswal
# GitHub: https://github.com/saralabiswal


from __future__ import annotations

from dataclasses import asdict, dataclass, field
from typing import Any


@dataclass(frozen=True)
class Document:
    """Source document before chunking.

    Purpose: carry text plus Access Control List groups, metadata, freshness,
    and source Uniform Resource Identifier into the ingestion pipeline.
    """

    doc_id: str
    title: str
    text: str

    # `acl_groups` means Access Control List groups. These are the enterprise
    # groups allowed to retrieve this document after it has been chunked.
    acl_groups: list[str]

    metadata: dict[str, str] = field(default_factory=dict)
    updated_at: int = 0

    # `source_uri` means source Uniform Resource Identifier. It points back to
    # the original system/document location for citation and audit purposes.
    source_uri: str = ""


@dataclass(frozen=True)
class Chunk:
    """Retrievable document fragment with inherited source controls."""

    chunk_id: str
    doc_id: str
    title: str
    text: str

    # Inherited Access Control List groups from the source document. Retrieval
    # checks the requesting user's groups against this list before returning the
    # chunk as evidence.
    acl_groups: list[str]

    metadata: dict[str, str]
    updated_at: int
    source_uri: str
    tokens: set[str]


@dataclass(frozen=True)
class QueryRequest:
    """Sequence 05: typed query request submitted to the Retrieval-Augmented Generation service.

    RAG means Retrieval-Augmented Generation: retrieve trusted source chunks
    first, then generate or shape an answer from those sources.
    """

    query: str
    user_id: str

    # `groups` are the requester's enterprise identity groups. Retrieval uses
    # them to enforce Access Control List checks against each chunk.
    groups: list[str]

    filters: dict[str, str] = field(default_factory=dict)
    top_k: int = 3


@dataclass(frozen=True)
class Citation:
    """Source evidence returned with an answer."""

    doc_id: str
    chunk_id: str
    title: str
    source_uri: str
    updated_at: int
    quote: str


@dataclass(frozen=True)
class RetrievalHit:
    """Scored chunk returned by the retrieval index."""

    chunk: Chunk
    score: float


@dataclass(frozen=True)
class RagAnswer:
    """Stable response for answered, no-answer, or needs-review outcomes."""

    status: str
    answer: str
    citations: list[Citation]
    retrieved_chunk_ids: list[str]
    conflict_detected: bool = False
    denied_chunk_count: int = 0

    def to_dict(self) -> dict[str, Any]:
        """Convert the answer and nested citations into plain dictionaries."""

        return asdict(self)
