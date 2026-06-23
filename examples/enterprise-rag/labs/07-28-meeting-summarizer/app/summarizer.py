"""Deterministic map-reduce meeting summarizer."""
# Author: Sarala Biswal
# LinkedIn: https://www.linkedin.com/in/saralabiswal
# GitHub: https://github.com/saralabiswal


from __future__ import annotations

import re

from .schemas import ActionItem, TranscriptChunk


class ChunkSummarizer:
    """Summarize each transcript chunk independently."""

    def summarize(self, chunk: TranscriptChunk) -> str:
        """Sequence 04: map-stage summary for one chunk."""

        first_sentence = re.split(r"(?<=[.!?])\s+", chunk.text.strip())[0]
        return first_sentence.strip()


class SummaryReducer:
    """Combine chunk summaries into a final meeting summary."""

    def reduce(self, title: str, chunk_summaries: list[str]) -> str:
        """Sequence 05: reduce map summaries into one concise summary."""

        if not chunk_summaries:
            return f"{title}: no transcript content available."
        return f"{title}: " + " ".join(chunk_summaries)


class ActionItemExtractor:
    """Extract action items from explicit `ACTION owner: task` markers."""

    def extract(self, transcript: str) -> list[ActionItem]:
        """Sequence 06: extract deterministic action items."""

        items: list[ActionItem] = []
        for owner, task in re.findall(r"ACTION\s+([A-Za-z0-9_ -]+):\s*([^.!?]+)", transcript):
            items.append(ActionItem(owner=owner.strip(), task=task.strip()))
        return items
