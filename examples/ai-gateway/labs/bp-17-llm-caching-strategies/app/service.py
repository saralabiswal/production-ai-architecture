"""Main orchestration for LLM caching strategies."""
# Author: Sarala Biswal
# LinkedIn: https://www.linkedin.com/in/saralabiswal
# GitHub: https://github.com/saralabiswal


from __future__ import annotations

from dataclasses import replace

from .audit import AuditLog
from .cache_store import LlmResponseCache
from .normalizer import cache_key, prompt_fingerprint, semantic_terms
from .policy import evaluate_request, should_bypass_cache
from .provider import DeterministicLlmProvider
from .schemas import CacheEntry, CacheRequest, CacheResponse


class LlmCachingService:
    """Run one model request through cache policy, lookup, provider, and audit."""

    def __init__(
        self,
        cache: LlmResponseCache | None = None,
        provider: DeterministicLlmProvider | None = None,
        audit: AuditLog | None = None,
    ) -> None:
        self.cache = cache or LlmResponseCache()
        self.provider = provider or DeterministicLlmProvider()
        self.audit = audit or AuditLog()
        self._idempotency_results: dict[str, CacheResponse] = {}

    def handle(self, request: CacheRequest) -> CacheResponse:
        """Sequence 01-10: execute a cache-aware LLM request.

        Read this method top to bottom. It is the lab's architecture in code:
        validate, bypass if needed, read cache, call provider on miss, write
        eligible responses, audit, then save idempotency result.
        """

        replayed = self._idempotency_results.get(request.idempotency_key)
        if replayed:
            return replace(replayed, replayed=True)

        policy_errors = evaluate_request(request)
        if policy_errors:
            return self._finish(request, "policy_denied", "", False, None, "none", policy_errors)

        fingerprint = prompt_fingerprint(request.task, request.content)
        terms = semantic_terms(request.task, request.content)
        key = cache_key(request.tenant_id, request.app_id, request.model, request.policy_version, fingerprint)
        bypass_reasons = should_bypass_cache(request)

        if not bypass_reasons and request.cache_mode in {"read_write", "semantic_read_write"}:
            exact = self.cache.get_exact(key)
            if exact:
                return self._finish(request, "cache_hit", exact.response_text, True, exact.cache_key, "exact", ["exact_cache_hit"])
            if request.cache_mode == "semantic_read_write":
                semantic = self.cache.get_semantic(
                    tenant_id=request.tenant_id,
                    app_id=request.app_id,
                    model=request.model,
                    policy_version=request.policy_version,
                    terms=terms,
                )
                if semantic:
                    return self._finish(
                        request,
                        "cache_hit",
                        semantic.response_text,
                        True,
                        semantic.cache_key,
                        "semantic",
                        ["semantic_cache_hit"],
                    )

        result = self.provider.generate(request)
        should_write = not bypass_reasons and request.cache_mode in {"read_write", "semantic_read_write", "write_only"}
        if should_write:
            now = self.cache.clock.now()
            self.cache.put(
                CacheEntry(
                    cache_key=key,
                    tenant_id=request.tenant_id,
                    app_id=request.app_id,
                    model=request.model,
                    policy_version=request.policy_version,
                    prompt_fingerprint=fingerprint,
                    semantic_terms=terms,
                    response_text=result.text,
                    created_at_seconds=now,
                    expires_at_seconds=now + request.freshness_seconds,
                    source_request_id=request.request_id,
                    tags=[
                        f"tenant:{request.tenant_id}",
                        f"app:{request.app_id}",
                        f"model:{request.model}",
                        f"policy:{request.policy_version}",
                    ],
                )
            )
            return self._finish(request, "cache_miss", result.text, False, key, "provider_write", ["provider_called", "cache_stored"])

        reasons = ["provider_called", *bypass_reasons]
        return self._finish(request, "cache_bypass", result.text, False, None, "bypass", reasons)

    def invalidate_by_tag(self, tag: str) -> int:
        """Invalidate related cache entries, for example after policy rollout."""

        return self.cache.invalidate_by_tag(tag)

    def _finish(
        self,
        request: CacheRequest,
        status: str,
        text: str,
        cached: bool,
        key: str | None,
        strategy: str,
        reason_codes: list[str],
    ) -> CacheResponse:
        """Write audit and save the idempotency result in one place."""

        event = self.audit.write(request, status, strategy, key, reason_codes)
        response = CacheResponse(
            request_id=request.request_id,
            status=status,
            text=text,
            cached=cached,
            cache_key=key,
            strategy=strategy,
            reason_codes=list(reason_codes),
            provider_call_count=self.provider.call_count,
            audit_event_id=event.event_id,
        )
        self._idempotency_results[request.idempotency_key] = response
        return response
