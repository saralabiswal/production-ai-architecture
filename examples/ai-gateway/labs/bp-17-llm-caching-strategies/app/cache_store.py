"""Exact and semantic-style response cache."""
# Author: Sarala Biswal
# LinkedIn: https://www.linkedin.com/in/saralabiswal
# GitHub: https://github.com/saralabiswal


from __future__ import annotations

from .schemas import CacheEntry


class ManualClock:
    """Small controllable clock so tests can prove time-to-live behavior."""

    def __init__(self, start_seconds: int = 1_700_000_000) -> None:
        self._now = start_seconds

    def now(self) -> int:
        """Return current test time."""

        return self._now

    def advance(self, seconds: int) -> None:
        """Move test time forward without sleeping."""

        self._now += seconds


class LlmResponseCache:
    """In-memory cache that models production cache safety boundaries."""

    def __init__(self, clock: ManualClock | None = None) -> None:
        self.clock = clock or ManualClock()
        self._entries: dict[str, CacheEntry] = {}

    @property
    def entries(self) -> list[CacheEntry]:
        """Return entries for tests and readers."""

        return list(self._entries.values())

    def get_exact(self, cache_key: str) -> CacheEntry | None:
        """Sequence 04: return an exact cache hit if the entry is still fresh."""

        entry = self._entries.get(cache_key)
        if not entry:
            return None
        if entry.expires_at_seconds < self.clock.now():
            return None
        return entry

    def get_semantic(
        self,
        *,
        tenant_id: str,
        app_id: str,
        model: str,
        policy_version: str,
        terms: set[str],
    ) -> CacheEntry | None:
        """Sequence 05: find a same-context response with overlapping meaning.

        The lab's semantic strategy requires the same tenant, app, model, and
        policy version before comparing terms. This prevents "similar prompt"
        logic from crossing security or policy boundaries.
        """

        if not terms:
            return None
        for entry in self._entries.values():
            if entry.expires_at_seconds < self.clock.now():
                continue
            if (
                entry.tenant_id,
                entry.app_id,
                entry.model,
                entry.policy_version,
            ) != (tenant_id, app_id, model, policy_version):
                continue
            overlap = terms & entry.semantic_terms
            required = max(1, min(len(terms), len(entry.semantic_terms)) // 2)
            if len(overlap) >= required:
                return entry
        return None

    def put(self, entry: CacheEntry) -> None:
        """Sequence 08: store a provider result with explicit expiry metadata."""

        self._entries[entry.cache_key] = entry

    def invalidate_by_tag(self, tag: str) -> int:
        """Remove entries carrying a tag, such as `policy:v2` or `tenant:t1`."""

        keys = [key for key, entry in self._entries.items() if tag in entry.tags]
        for key in keys:
            del self._entries[key]
        return len(keys)
