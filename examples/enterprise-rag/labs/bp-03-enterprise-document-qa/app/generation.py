"""Deterministic answer composition for Enterprise Document Q&A."""
# Author: Sarala Biswal
# LinkedIn: https://www.linkedin.com/in/saralabiswal
# GitHub: https://github.com/saralabiswal


from __future__ import annotations

from .schemas import Citation, DocumentQuestion, RetrievalHit


class ExtractiveAnswerComposer:
    """Compose an answer only from retrieved evidence.

    Purpose: keep the lab explainable. Production systems may call a Large
    Language Model here, but the source retrieval, access checks, citation
    creation, freshness checks, and conflict checks should stay outside the
    model call.
    """

    def compose(
        self,
        request: DocumentQuestion,
        hits: list[RetrievalHit],
        citations: list[Citation],
    ) -> str:
        """Sequence 16: create a source-grounded answer from the top hit."""

        top_hit = hits[0]
        top_citation = citations[0]
        return (
            f"Based on {top_citation.title}, {top_hit.chunk.text} "
            f"(source: {top_citation.source_uri})"
        )
