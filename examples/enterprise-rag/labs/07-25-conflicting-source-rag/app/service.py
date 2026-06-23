"""Main orchestration for conflicting-source RAG."""
# Author: Sarala Biswal
# LinkedIn: https://www.linkedin.com/in/saralabiswal
# GitHub: https://github.com/saralabiswal


from __future__ import annotations

from dataclasses import replace

from .answer import ConflictAwareAnswerComposer
from .audit import AuditLog
from .conflicts import ConflictDetector
from .corpus import SourceCorpus
from .retrieval import EvidenceRetriever
from .schemas import RagRequest, RagResponse


class ConflictingSourceRagService:
    """Retrieve evidence, detect conflicts, answer or route to review."""

    def __init__(self, corpus: SourceCorpus | None = None, audit: AuditLog | None = None) -> None:
        self.corpus = corpus or SourceCorpus()
        self.retriever = EvidenceRetriever(self.corpus)
        self.detector = ConflictDetector()
        self.composer = ConflictAwareAnswerComposer()
        self.audit = audit or AuditLog()
        self._idempotency_results: dict[str, RagResponse] = {}

    def answer(self, request: RagRequest) -> RagResponse:
        """Sequence 01-07: permission-aware retrieval with conflict handling."""

        replayed = self._idempotency_results.get(request.idempotency_key)
        if replayed:
            return replace(replayed, replayed=True)

        if not request.user_groups:
            return self._finish(request, "policy_denied", "No access groups supplied.", [], ["missing_access_groups"])

        chunks = self.retriever.retrieve(request)
        report = self.detector.analyze(chunks)
        citations = [chunk.document.document_id for chunk in chunks]
        answer = self.composer.compose(request, chunks, report)
        if not chunks:
            return self._finish(request, "no_answer", answer, [], report.reason_codes)
        if report.has_conflict:
            return self._finish(request, "needs_review", answer, citations, report.reason_codes)
        return self._finish(request, "answered", answer, citations, report.reason_codes)

    def _finish(
        self,
        request: RagRequest,
        status: str,
        answer: str,
        citations: list[str],
        reason_codes: list[str],
    ) -> RagResponse:
        """Write audit and save idempotency result in one place."""

        event = self.audit.write(request, status, citations, reason_codes)
        response = RagResponse(
            request_id=request.request_id,
            status=status,
            answer=answer,
            citations=list(citations),
            reason_codes=list(reason_codes),
            audit_event_id=event.event_id,
        )
        self._idempotency_results[request.idempotency_key] = response
        return response
