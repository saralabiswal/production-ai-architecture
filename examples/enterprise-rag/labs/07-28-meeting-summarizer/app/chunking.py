"""Transcript chunking for batch summarization."""
# Author: Sarala Biswal
# LinkedIn: https://www.linkedin.com/in/saralabiswal
# GitHub: https://github.com/saralabiswal


from __future__ import annotations

import re

from .schemas import TranscriptChunk


def sentence_split(text: str) -> list[str]:
    """Split transcript into sentence-like pieces for deterministic tests."""

    return [part.strip() for part in re.split(r"(?<=[.!?])\s+", text.strip()) if part.strip()]


class TranscriptChunker:
    """Create bounded chunks so long meetings can be processed in parallel."""

    def __init__(self, sentences_per_chunk: int = 2) -> None:
        self.sentences_per_chunk = sentences_per_chunk

    def chunk(self, transcript: str) -> list[TranscriptChunk]:
        """Sequence 03: split transcript into map-stage chunks."""

        sentences = sentence_split(transcript)
        chunks = []
        for index in range(0, len(sentences), self.sentences_per_chunk):
            text = " ".join(sentences[index : index + self.sentences_per_chunk])
            chunks.append(TranscriptChunk(chunk_id=f"chunk_{len(chunks) + 1}", text=text))
        return chunks
