"""Typed contracts for the LLM caching strategies lab.

Caching looks simple until the boundaries are wrong. These dataclasses make the
cache boundary explicit: tenant, app, model, policy version, prompt fingerprint,
freshness, and idempotency are all part of the learning surface.
"""
# Author: Sarala Biswal
# LinkedIn: https://www.linkedin.com/in/saralabiswal
# GitHub: https://github.com/saralabiswal


from __future__ import annotations

from dataclasses import dataclass, field


@dataclass(frozen=True)
class CacheRequest:
    """Sequence 01: one gateway request that may use the cache.

    `cache_mode` is intentionally visible on the request so tests can show how
    different product routes choose different caching strategies:

    - `read_write`: exact-match reads and writes
    - `semantic_read_write`: exact reads first, then semantic-style reads
    - `write_only`: skip reads, but store the provider response
    - `no_cache`: skip reads and writes
    """

    request_id: str
    tenant_id: str
    app_id: str
    user_id: str
    task: str
    content: str
    model: str
    policy_version: str
    cache_mode: str
    freshness_seconds: int
    idempotency_key: str


@dataclass(frozen=True)
class CacheEntry:
    """One reusable LLM response stored under a governed cache key."""

    cache_key: str
    tenant_id: str
    app_id: str
    model: str
    policy_version: str
    prompt_fingerprint: str
    semantic_terms: set[str]
    response_text: str
    created_at_seconds: int
    expires_at_seconds: int
    source_request_id: str
    tags: list[str] = field(default_factory=list)


@dataclass(frozen=True)
class ProviderResult:
    """Deterministic provider response used by the lab."""

    text: str
    input_tokens: int
    output_tokens: int


@dataclass(frozen=True)
class CacheResponse:
    """Stable result returned for provider calls, cache hits, and replays."""

    request_id: str
    status: str
    text: str
    cached: bool
    cache_key: str | None
    strategy: str
    reason_codes: list[str]
    provider_call_count: int
    audit_event_id: str | None = None
    replayed: bool = False


@dataclass(frozen=True)
class AuditEvent:
    """Terminal evidence for cache behavior."""

    event_id: str
    request_id: str
    tenant_id: str
    status: str
    strategy: str
    cache_key: str | None
    reason_codes: list[str]
