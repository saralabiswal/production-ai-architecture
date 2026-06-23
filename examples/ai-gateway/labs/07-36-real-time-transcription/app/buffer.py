"""In-memory stream buffer."""
# Author: Sarala Biswal
# LinkedIn: https://www.linkedin.com/in/saralabiswal
# GitHub: https://github.com/saralabiswal


from __future__ import annotations

from .schemas import AudioChunk, StreamSession, StreamStartRequest


class StreamBufferStore:
    """Track active stream sessions and ordered text chunks."""

    def __init__(self) -> None:
        self.sessions: dict[str, StreamSession] = {}

    def create(self, request: StreamStartRequest) -> StreamSession:
        """Sequence 03: create mutable state for an admitted stream."""

        session = StreamSession(request.stream_id, request.tenant_id, request.locale)
        self.sessions[request.stream_id] = session
        return session

    def get(self, stream_id: str) -> StreamSession | None:
        """Return stream state if the stream is active or recently finalized."""

        return self.sessions.get(stream_id)

    def append(self, session: StreamSession, chunk: AudioChunk) -> tuple[bool, list[str]]:
        """Sequence 05: append an ordered chunk to the stream buffer."""

        # Real streaming protocols need ordering rules. The lab rejects out of
        # order chunks so the transcript remains deterministic and explainable.
        if chunk.sequence <= session.last_sequence:
            return False, ["out_of_order_or_duplicate_chunk"]
        session.chunks.append(chunk.text.strip())
        session.last_sequence = chunk.sequence
        if chunk.is_final:
            session.active = False
        return True, ["chunk_buffered"]
