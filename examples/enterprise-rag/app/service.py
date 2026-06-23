"""Main orchestration for the Enterprise Retrieval-Augmented Generation example.

Learning comment format:
- Sequence XX: maps code to `docs/diagrams/enterprise-rag/code-calling-sequence.md`.
- Purpose: explains why the method exists in the Retrieval-Augmented Generation
  architecture.
"""
# Author: Sarala Biswal
# LinkedIn: https://www.linkedin.com/in/saralabiswal
# GitHub: https://github.com/saralabiswal


from __future__ import annotations

import re

from .generation import AnswerGenerator, ExtractiveAnswerGenerator
from .schemas import Citation, Document, QueryRequest, RagAnswer, RetrievalHit
from .retrieval import InMemoryRagIndex

REFUND_FACT_RE = re.compile(r"refund window is (\d+) days", re.IGNORECASE)
# Conflict detector used by the learning example.
#
# Example matches:
#   "The refund window is 30 days." -> captures "30"
#   "The refund window is 45 days." -> captures "45"


class EnterpriseRagService:
    """Runs an enterprise Retrieval-Augmented Generation query."""

    def __init__(
        self,
        index: InMemoryRagIndex | None = None,
        generator: AnswerGenerator | None = None,
    ) -> None:
        """Wire the service to retrieval and answer-generation adapters."""

        self.index = index or InMemoryRagIndex()
        self.generator = generator or ExtractiveAnswerGenerator()

    def ingest(self, documents: list[Document]) -> None:
        """Sequence 01-04: ingest source documents into retrievable chunks."""

        # The service delegates chunk creation to the index.
        #
        # Example:
        #   2 source documents -> chunk_document(...) for each document
        #   resulting chunks are stored in the in-memory index
        self.index.ingest(documents)

    def answer(self, request: QueryRequest) -> RagAnswer:
        """Sequence 05-12d: retrieve sources and shape a grounded answer.

        Purpose: enforce source access, cite retrieved chunks, detect conflicts,
        and return an explicit status instead of a free-form answer string.
        """

        # Sequence 06-08: search returns accessible hits plus a count of matching
        # chunks denied by Access Control List checks.
        #
        # Example:
        #   query = "refund policy"
        #   support chunk matches and passes permissions -> hits
        #   legal chunk matches but user lacks "legal" group -> denied_count + 1
        hits, denied_count = self.index.search(request)
        if not hits:
            # Sequence 09a-10a: no accessible sources means no answer.
            #
            # This is safer than guessing. A Retrieval-Augmented Generation
            # system should not answer when it found no allowed evidence.
            return RagAnswer(
                status="no_answer",
                answer="No accessible source matched the query.",
                citations=[],
                retrieved_chunk_ids=[],
                denied_chunk_count=denied_count,
            )

        # Citations are generated before answer shaping so every non-empty result
        # carries source evidence.
        #
        # Example citation fields:
        #   doc_id, chunk_id, title, source_uri, updated_at, quote
        citations = [self._citation(hit) for hit in hits]

        # Sequence 09b: conflict detection catches inconsistent source facts and
        # routes the answer to review.
        #
        # Example:
        #   one chunk says refund window is 30 days
        #   another chunk says refund window is 45 days
        #   result -> status "needs_review"
        conflicts = self._conflicting_refund_windows(hits)
        if conflicts:
            return RagAnswer(
                status="needs_review",
                answer="Conflicting source facts were found; route this answer to review before responding.",
                citations=citations,
                retrieved_chunk_ids=[hit.chunk.chunk_id for hit in hits],
                conflict_detected=True,
                denied_chunk_count=denied_count,
            )

        # Sequence 10d-11d: generate the final answer from retrieved evidence.
        #
        # The default generator is deterministic and uses the top chunk. Optional
        # cloud adapters can call a Large Language Model while keeping citation
        # creation and conflict handling here in the service.
        return RagAnswer(
            status="answered",
            answer=self.generator.generate(request, hits, citations),
            citations=citations,
            retrieved_chunk_ids=[hit.chunk.chunk_id for hit in hits],
            denied_chunk_count=denied_count,
        )

    def _citation(self, hit: RetrievalHit) -> Citation:
        """Sequence 10c/10d: convert one retrieval hit into a citation."""

        chunk = hit.chunk
        # A citation is the evidence packet returned with the answer.
        #
        # Example:
        #   quote = chunk.text
        #   source_uri = "kb://password-reset"
        #
        # This lets a reader verify which source supported the answer.
        return Citation(
            doc_id=chunk.doc_id,
            chunk_id=chunk.chunk_id,
            title=chunk.title,
            source_uri=chunk.source_uri,
            updated_at=chunk.updated_at,
            quote=chunk.text,
        )

    def _conflicting_refund_windows(self, hits: list[RetrievalHit]) -> bool:
        """Sequence 09b: detect conflicting refund-window facts in retrieved hits."""

        # Collect every refund-window number found in the retrieved evidence.
        #
        # Example:
        #   hits contain "refund window is 30 days" and "refund window is 45 days"
        #   facts = {"30", "45"}
        #   len(facts) > 1 -> conflict_detected
        facts = {
            match.group(1)
            for hit in hits
            for match in REFUND_FACT_RE.finditer(hit.chunk.text)
        }
        return len(facts) > 1
