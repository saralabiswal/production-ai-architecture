"""Deterministic streaming transcriber."""
# Author: Sarala Biswal
# LinkedIn: https://www.linkedin.com/in/saralabiswal
# GitHub: https://github.com/saralabiswal


from __future__ import annotations

from .schemas import StreamSession


class StreamingTranscriber:
    """Produce partial and final transcripts from buffered chunks."""

    def transcribe(self, session: StreamSession, final: bool) -> str:
        """Sequence 06: convert buffered chunks into transcript text."""

        # In production this boundary would call a streaming speech-to-text
        # provider. Here, joining chunk text makes partial and final transcript
        # behavior deterministic for tests and code reading.
        transcript = " ".join(part for part in session.chunks if part).strip()
        if final:
            return transcript
        return transcript + (" ..." if transcript else "")
