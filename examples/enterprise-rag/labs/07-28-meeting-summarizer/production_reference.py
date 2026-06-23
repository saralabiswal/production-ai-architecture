"""Production reference sketch for meeting summarization at scale."""
# Author: Sarala Biswal
# LinkedIn: https://www.linkedin.com/in/saralabiswal
# GitHub: https://github.com/saralabiswal


from __future__ import annotations

from typing import Protocol


class MeetingAccessService(Protocol):
    def allowed(self, user_context: dict, meeting_metadata: dict) -> bool:
        """Return True when the requester can summarize the meeting."""


class TranscriptStore(Protocol):
    def load(self, meeting_id: str) -> dict:
        """Return transcript, speakers, timestamps, chat, and metadata."""


class SummarizationQueue(Protocol):
    def enqueue(self, job: dict) -> str:
        """Queue bulk or asynchronous summarization work."""


class SummaryModel(Protocol):
    def summarize_chunk(self, chunk: dict) -> dict:
        """Return chunk summary with evidence spans."""

    def reduce(self, chunk_summaries: list[dict]) -> dict:
        """Return final summary, decisions, and action items."""


class SummaryAuditSink(Protocol):
    def write(self, event: dict) -> None:
        """Persist access, chunking, model, output, and status evidence."""


# Production path:
# 1. Validate meeting access and retention policy.
# 2. Load transcript and metadata.
# 3. Queue bulk jobs or process interactive jobs.
# 4. Chunk transcript by speaker/time/token budget.
# 5. Summarize chunks and reduce final output.
# 6. Extract decisions and action items.
# 7. Store summary artifact and audit evidence.
