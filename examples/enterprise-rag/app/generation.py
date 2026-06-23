"""Answer-generation boundary for Enterprise Retrieval-Augmented Generation."""
# Author: Sarala Biswal
# LinkedIn: https://www.linkedin.com/in/saralabiswal
# GitHub: https://github.com/saralabiswal


from __future__ import annotations

from typing import Protocol

from .schemas import Citation, QueryRequest, RetrievalHit


class AnswerGenerator(Protocol):
    """Adapter boundary for answer generation after retrieval."""

    def generate(
        self,
        request: QueryRequest,
        hits: list[RetrievalHit],
        citations: list[Citation],
    ) -> str:
        """Return an answer grounded in retrieved hits and citations."""

        ...


class ExtractiveAnswerGenerator:
    """Default deterministic answer generator used by the minimum viable product."""

    def generate(
        self,
        request: QueryRequest,
        hits: list[RetrievalHit],
        citations: list[Citation],
    ) -> str:
        """Return the same top-chunk answer the service originally produced."""

        # The retrieval index sorts hits before this generator is called. The
        # first hit is the strongest accessible evidence.
        #
        # Example:
        #   hits[0].chunk.title = "Password Reset"
        #   hits[0].chunk.text = "Password reset requires identity verification."
        #   answer = "Based on Password Reset: Password reset requires identity verification."
        top = hits[0].chunk
        return f"Based on {top.title}: {top.text}"
