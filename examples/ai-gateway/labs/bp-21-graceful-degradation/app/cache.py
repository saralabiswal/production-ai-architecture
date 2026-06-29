"""Small response cache used as the first fallback option."""
# Author: Sarala Biswal
# LinkedIn: https://www.linkedin.com/in/saralabiswal
# GitHub: https://github.com/saralabiswal


from __future__ import annotations

from .schemas import DegradationRequest


class ResponseCache:
    """Store last known good responses by tenant and task."""

    def __init__(self) -> None:
        self._entries: dict[str, str] = {}

    def key_for(self, request: DegradationRequest) -> str:
        """Build a scoped cache key for fallback reuse."""

        return f"{request.tenant_id}:{request.task.lower().strip()}"

    def get(self, request: DegradationRequest) -> str | None:
        """Sequence 04: return a cached fallback when allowed and available."""

        return self._entries.get(self.key_for(request))

    def put(self, request: DegradationRequest, text: str) -> None:
        """Save a successful model response as the next last-known-good answer."""

        self._entries[self.key_for(request)] = text
