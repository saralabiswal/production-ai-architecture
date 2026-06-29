"""Main orchestration for meeting summarization at scale."""
# Author: Sarala Biswal
# LinkedIn: https://www.linkedin.com/in/saralabiswal
# GitHub: https://github.com/saralabiswal


from __future__ import annotations

from dataclasses import replace

from .audit import AuditLog
from .chunking import TranscriptChunker
from .policy import evaluate_request
from .scheduler import BatchScheduler
from .schemas import SummaryResponse, SummarizeRequest
from .summarizer import ActionItemExtractor, ChunkSummarizer, SummaryReducer


class MeetingSummarizerService:
    """Authorize, chunk, summarize, reduce, extract actions, audit, replay."""

    def __init__(
        self,
        chunker: TranscriptChunker | None = None,
        scheduler: BatchScheduler | None = None,
        audit: AuditLog | None = None,
    ) -> None:
        self.chunker = chunker or TranscriptChunker()
        self.scheduler = scheduler or BatchScheduler()
        self.chunk_summarizer = ChunkSummarizer()
        self.reducer = SummaryReducer()
        self.actions = ActionItemExtractor()
        self.audit = audit or AuditLog()
        self._idempotency_results: dict[str, SummaryResponse] = {}

    def summarize(self, request: SummarizeRequest) -> SummaryResponse:
        """Sequence 01-08: run the meeting summarization workflow."""

        replayed = self._idempotency_results.get(request.idempotency_key)
        if replayed:
            return replace(replayed, replayed=True)

        policy_errors = evaluate_request(request)
        if policy_errors:
            return self._finish(request, "policy_denied", "", [], 0, policy_errors)

        if self.scheduler.should_queue(request):
            self.scheduler.enqueue(request)
            return self._finish(request, "queued", "", [], 0, ["bulk_job_queued"])

        chunks = self.chunker.chunk(request.meeting.transcript)
        chunk_summaries = [self.chunk_summarizer.summarize(chunk) for chunk in chunks]
        summary = self.reducer.reduce(request.meeting.title, chunk_summaries)
        action_items = self.actions.extract(request.meeting.transcript)
        return self._finish(request, "completed", summary, action_items, len(chunks), ["summary_completed"])

    def _finish(
        self,
        request: SummarizeRequest,
        status: str,
        summary: str,
        action_items,
        chunk_count: int,
        reason_codes: list[str],
    ) -> SummaryResponse:
        """Write audit and save idempotency result in one place."""

        event = self.audit.write(request, status, reason_codes)
        response = SummaryResponse(
            request_id=request.request_id,
            status=status,
            summary=summary,
            action_items=list(action_items),
            chunk_count=chunk_count,
            reason_codes=list(reason_codes),
            audit_event_id=event.event_id,
        )
        self._idempotency_results[request.idempotency_key] = response
        return response
