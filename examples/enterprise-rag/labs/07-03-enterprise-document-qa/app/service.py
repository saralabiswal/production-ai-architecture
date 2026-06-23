"""Main orchestration for the Enterprise Document Q&A lab."""
# Author: Sarala Biswal
# LinkedIn: https://www.linkedin.com/in/saralabiswal
# GitHub: https://github.com/saralabiswal


from __future__ import annotations

from dataclasses import replace

from .audit import AuditLog
from .evidence import conflicting_refund_windows, stale_chunk_ids
from .generation import ExtractiveAnswerComposer
from .policy import evaluate_question
from .retrieval import EnterpriseDocumentIndex
from .schemas import (
    AuditEvent,
    Citation,
    DocumentAnswer,
    DocumentQuestion,
    EnterpriseDocument,
    RetrievalHit,
)


class EnterpriseDocumentQaService:
    """Answer enterprise document questions with source controls."""

    def __init__(
        self,
        index: EnterpriseDocumentIndex | None = None,
        composer: ExtractiveAnswerComposer | None = None,
        audit: AuditLog | None = None,
    ) -> None:
        """Wire the service to its replaceable boundaries."""

        self.index = index or EnterpriseDocumentIndex()
        self.composer = composer or ExtractiveAnswerComposer()
        self.audit = audit or AuditLog()
        self._idempotency_results: dict[str, DocumentAnswer] = {}

    def ingest(self, documents: list[EnterpriseDocument]) -> None:
        """Sequence 02-04: ingest source documents into the retrieval index."""

        self.index.ingest(documents)

    def answer(self, request: DocumentQuestion) -> DocumentAnswer:
        """Sequence 05-18: answer one enterprise document question.

        Purpose: keep the production Q&A control path explicit: idempotency,
        request policy, retrieval, access control, citations, freshness, conflict
        detection, answer shaping, and audit.
        """

        # Gate 0: idempotency happens before any policy, retrieval, generation,
        # or audit work. A retry with the same key should return the original
        # terminal result instead of running the workflow again.
        if request.idempotency_key in self._idempotency_results:
            return replace(self._idempotency_results[request.idempotency_key], replayed=True)

        # Gate 1: request policy stops malformed or unsafe questions before they
        # enter retrieval. Example: a user pasting `password=...` is blocked.
        policy = evaluate_question(request)
        if not policy.allowed:
            return self._finish(
                request,
                DocumentAnswer(
                    status="policy_denied",
                    answer="The question was blocked by request policy.",
                    citations=[],
                    retrieved_chunk_ids=[],
                    reason_codes=policy.reason_codes,
                ),
            )

        # Gate 2-5 live inside the index: query scoring, metadata filters, Access
        # Control List group checks, and classification checks.
        hits, denied_count = self.index.search(request)

        if not hits:
            # No accessible evidence means no answer. The system may know that
            # matching chunks existed through `denied_count`, but it still cannot
            # expose their content or answer from them.
            return self._finish(
                request,
                DocumentAnswer(
                    status="no_answer",
                    answer="No accessible enterprise source matched the question.",
                    citations=[],
                    retrieved_chunk_ids=[],
                    reason_codes=["no_accessible_evidence"],
                    denied_chunk_count=denied_count,
                ),
            )

        citations = [self._citation(hit) for hit in hits]
        retrieved_chunk_ids = [hit.chunk.chunk_id for hit in hits]

        # Gate 6: freshness policy. If retrieved evidence is older than the
        # caller's threshold, route to review instead of returning stale guidance.
        stale_ids = stale_chunk_ids(request, hits)
        if stale_ids:
            return self._finish(
                request,
                DocumentAnswer(
                    status="needs_review",
                    answer="Retrieved evidence is older than the required freshness threshold.",
                    citations=citations,
                    retrieved_chunk_ids=retrieved_chunk_ids,
                    reason_codes=["stale_evidence"],
                    denied_chunk_count=denied_count,
                    stale_chunk_ids=stale_ids,
                ),
            )

        # Gate 7: conflict policy. The lab uses refund-window facts as a concrete
        # example of contradictory evidence that should not be hidden in a final
        # answer.
        if conflicting_refund_windows(hits):
            return self._finish(
                request,
                DocumentAnswer(
                    status="needs_review",
                    answer="Conflicting source facts were found; route the answer to review.",
                    citations=citations,
                    retrieved_chunk_ids=retrieved_chunk_ids,
                    reason_codes=["conflicting_evidence"],
                    denied_chunk_count=denied_count,
                    conflict_detected=True,
                ),
            )

        # Gate 8: answer composition. The default composer is deterministic and
        # extractive. A production adapter can call a Large Language Model here,
        # but only after retrieval, access, citation, freshness, and conflict
        # checks are complete.
        return self._finish(
            request,
            DocumentAnswer(
                status="answered",
                answer=self.composer.compose(request, hits, citations),
                citations=citations,
                retrieved_chunk_ids=retrieved_chunk_ids,
                denied_chunk_count=denied_count,
            ),
        )

    def _citation(self, hit: RetrievalHit) -> Citation:
        """Sequence 14: convert one retrieval hit into a citation."""

        chunk = hit.chunk
        return Citation(
            doc_id=chunk.doc_id,
            chunk_id=chunk.chunk_id,
            title=chunk.title,
            source_uri=chunk.source_uri,
            updated_at=chunk.updated_at,
            quote=chunk.text,
        )

    def _finish(self, request: DocumentQuestion, answer: DocumentAnswer) -> DocumentAnswer:
        """Sequence 17-18: save idempotency result and write audit."""

        self._idempotency_results[request.idempotency_key] = answer
        self.audit.write(
            AuditEvent(
                request_id=request.request_id,
                tenant_id=request.user.tenant_id,
                user_id=request.user.user_id,
                status=answer.status,
                reason_codes=list(answer.reason_codes),
                retrieved_chunk_ids=list(answer.retrieved_chunk_ids),
                denied_chunk_count=answer.denied_chunk_count,
            )
        )
        return answer
