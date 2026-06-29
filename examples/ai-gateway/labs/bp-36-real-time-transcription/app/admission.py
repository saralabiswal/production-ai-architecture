"""Admission control for concurrent transcription streams."""
# Author: Sarala Biswal
# LinkedIn: https://www.linkedin.com/in/saralabiswal
# GitHub: https://github.com/saralabiswal


from __future__ import annotations


class StreamAdmissionController:
    """Limit active streams so the transcription service stays within capacity."""

    def __init__(self, max_concurrent_streams: int = 2) -> None:
        self.max_concurrent_streams = max_concurrent_streams
        self.active_streams: set[str] = set()

    def admit(self, stream_id: str) -> tuple[bool, list[str]]:
        """Sequence 02: admit or reject a stream before accepting chunks."""

        # Concurrency admission is a platform-control gate. It protects latency
        # for already-admitted streams instead of letting every stream degrade.
        if len(self.active_streams) >= self.max_concurrent_streams and stream_id not in self.active_streams:
            return False, ["concurrency_limit_exceeded"]
        self.active_streams.add(stream_id)
        return True, ["stream_admitted"]

    def release(self, stream_id: str) -> None:
        """Release capacity when a stream reaches its final transcript."""

        self.active_streams.discard(stream_id)
