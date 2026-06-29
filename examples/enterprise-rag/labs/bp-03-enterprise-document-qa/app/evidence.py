"""Evidence validation helpers for Enterprise Document Q&A."""
# Author: Sarala Biswal
# LinkedIn: https://www.linkedin.com/in/saralabiswal
# GitHub: https://github.com/saralabiswal


from __future__ import annotations

import re

from .schemas import DocumentQuestion, RetrievalHit


REFUND_WINDOW_RE = re.compile(r"refund window is (\d+) days", re.IGNORECASE)


def stale_chunk_ids(request: DocumentQuestion, hits: list[RetrievalHit]) -> list[str]:
    """Sequence 12: return retrieved chunks older than the freshness threshold."""

    if request.min_updated_at <= 0:
        return []

    return [
        hit.chunk.chunk_id
        for hit in hits
        if hit.chunk.updated_at < request.min_updated_at
    ]


def conflicting_refund_windows(hits: list[RetrievalHit]) -> bool:
    """Sequence 13: detect conflicting refund-window facts in evidence.

    Purpose: show a concrete conflict policy. Production systems would use more
    robust claim extraction, source ranking, policy ownership, and review queues.
    """

    facts = {
        match.group(1)
        for hit in hits
        for match in REFUND_WINDOW_RE.finditer(hit.chunk.text)
    }
    return len(facts) > 1
