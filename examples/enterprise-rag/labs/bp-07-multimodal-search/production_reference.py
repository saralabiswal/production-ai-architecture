"""Production reference sketch for Multi-modal Search.

This file is intentionally not wired into the lab tests. It shows the
production boundaries that replace the in-memory MVP pieces.
"""
# Author: Sarala Biswal
# LinkedIn: https://www.linkedin.com/in/saralabiswal
# GitHub: https://github.com/saralabiswal


from __future__ import annotations

from dataclasses import dataclass
from typing import Protocol


@dataclass(frozen=True)
class ExtractedMediaSignals:
    """Normalized signals extracted from one source asset."""

    text: str
    visual_labels: list[str]
    optical_character_recognition_text: str
    transcript: str
    metadata: dict[str, str]
    extraction_version: str


@dataclass(frozen=True)
class EmbeddingRecord:
    """One model-produced vector plus the metadata needed for safe retrieval."""

    asset_id: str
    modality: str
    vector: list[float]
    tenant_id: str
    acl_groups: list[str]
    classification: str
    embedding_model_version: str


class MediaExtractionPipeline(Protocol):
    """Production boundary for document, image, audio, and video extraction."""

    def extract(self, source_uri: str) -> ExtractedMediaSignals:
        """Return text, optical character recognition, labels, transcript, and metadata."""


class EmbeddingModel(Protocol):
    """Production boundary for text, image, audio, or video embedding calls."""

    def embed(self, text_or_media_reference: str, modality: str) -> list[float]:
        """Return a vector representation for the requested modality."""


class VectorIndex(Protocol):
    """Production boundary for hybrid lexical plus vector retrieval."""

    def upsert(self, records: list[EmbeddingRecord]) -> None:
        """Store versioned embeddings and access metadata."""

    def search(self, query_vector: list[float], filters: dict[str, str], limit: int) -> list[dict]:
        """Return candidate records before final access filtering and reranking."""


class AccessPolicyFilter(Protocol):
    """Production boundary for permission checks against source-system metadata."""

    def allowed(self, candidate: dict, user_context: dict) -> bool:
        """Return True only when the caller can see this candidate."""


class CrossModalReranker(Protocol):
    """Production boundary for reranking candidates from different modalities."""

    def rerank(self, query: str, candidates: list[dict], timeout_ms: int) -> list[dict]:
        """Return candidates sorted by final relevance before response shaping."""


class SearchAuditSink(Protocol):
    """Production boundary for terminal search evidence."""

    def write(self, event: dict) -> None:
        """Persist returned asset IDs, denied counts, model versions, and reason codes."""


# Example production control path:
#
# 1. Ingest asset from repository, object storage, or media service.
# 2. Extract text, optical character recognition text, labels, captions, and transcripts.
# 3. Generate embeddings for the fields that should be searched semantically.
# 4. Upsert embeddings with tenant, classification, and Access Control List metadata.
# 5. At query time, validate request policy and create query embeddings.
# 6. Retrieve bounded candidates from lexical and vector indexes.
# 7. Enforce access policy before returning any candidate details.
# 8. Rerank access-approved candidates across modalities.
# 9. Return result snippets, source links, matched modalities, and reason codes.
# 10. Write audit and feedback events for evaluation and ranking improvement.
