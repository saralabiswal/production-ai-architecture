"""Latency policy for transcription chunks."""
# Author: Sarala Biswal
# LinkedIn: https://www.linkedin.com/in/saralabiswal
# GitHub: https://github.com/saralabiswal


from __future__ import annotations

from .schemas import AudioChunk, StreamSession

LATENCY_BUDGET_MS = 300


class TranscriptionLatencyPolicy:
    """Mark streams degraded when chunks exceed the real-time budget."""

    def evaluate(self, session: StreamSession, chunk: AudioChunk) -> list[str]:
        """Sequence 04: check whether the chunk stayed inside latency budget."""

        if chunk.processing_latency_ms > LATENCY_BUDGET_MS:
            session.degraded = True
            return ["latency_budget_exceeded"]
        return ["latency_budget_met"]
