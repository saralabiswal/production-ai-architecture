"""Production reference sketch for LLM caching strategies."""
# Author: Sarala Biswal
# LinkedIn: https://www.linkedin.com/in/saralabiswal
# GitHub: https://github.com/saralabiswal


from __future__ import annotations

from typing import Protocol


class CachePolicyEngine(Protocol):
    def evaluate(self, request_context: dict) -> dict:
        """Return cache mode, TTL, allowed strategies, and bypass reasons."""


class ExactCacheStore(Protocol):
    def get(self, key: str) -> dict | None:
        """Return a fresh exact cache entry or None."""

    def put(self, key: str, value: dict, ttl_seconds: int, tags: list[str]) -> None:
        """Store a response with expiry and invalidation tags."""


class SemanticCacheIndex(Protocol):
    def search(self, embedding: list[float], filters: dict, threshold: float) -> dict | None:
        """Return a same-context semantic cache hit when similarity is high enough."""


class ProviderClient(Protocol):
    def generate(self, request: dict) -> dict:
        """Call the Large Language Model provider on cache miss or bypass."""


class CacheAuditSink(Protocol):
    def write(self, event: dict) -> None:
        """Persist cache hit, miss, bypass, invalidation, and replay evidence."""


# Production path:
# 1. Evaluate route-level cache policy.
# 2. Build a cache key from tenant, app, route, model, parameters, prompt, and policy versions.
# 3. Bypass cache for sensitive or non-cacheable requests.
# 4. Try exact cache lookup.
# 5. Try semantic cache lookup only for approved low-risk routes.
# 6. Call the provider on miss.
# 7. Store eligible responses with TTL and invalidation tags.
# 8. Emit metrics and audit evidence.
