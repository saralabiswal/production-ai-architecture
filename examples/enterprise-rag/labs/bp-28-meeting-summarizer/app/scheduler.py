"""Simple batch scheduling model."""
# Author: Sarala Biswal
# LinkedIn: https://www.linkedin.com/in/saralabiswal
# GitHub: https://github.com/saralabiswal


from __future__ import annotations

from .schemas import SummarizeRequest


class BatchScheduler:
    """Track bulk jobs that should be processed asynchronously."""

    def __init__(self) -> None:
        self.queued_request_ids: list[str] = []

    def should_queue(self, request: SummarizeRequest) -> bool:
        """Sequence 03a: queue bulk jobs so interactive capacity is protected."""

        return request.priority == "bulk"

    def enqueue(self, request: SummarizeRequest) -> None:
        """Store queued request ID for tests and readers."""

        self.queued_request_ids.append(request.request_id)
