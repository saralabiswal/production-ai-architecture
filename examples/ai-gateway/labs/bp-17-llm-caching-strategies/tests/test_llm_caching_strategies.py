# Author: Sarala Biswal
# LinkedIn: https://www.linkedin.com/in/saralabiswal
# GitHub: https://github.com/saralabiswal

from __future__ import annotations

import sys
import unittest
from pathlib import Path

LAB_ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(LAB_ROOT))

from app.schemas import CacheRequest
from app.service import LlmCachingService


def request(
    *,
    key: str,
    tenant: str = "tenant_a",
    app: str = "support",
    task: str = "Answer the question",
    content: str = "What is Java?",
    model: str = "mock-large",
    policy: str = "policy_v1",
    mode: str = "read_write",
    freshness: int = 60,
) -> CacheRequest:
    return CacheRequest(
        request_id=f"req_{key}",
        tenant_id=tenant,
        app_id=app,
        user_id="user_1",
        task=task,
        content=content,
        model=model,
        policy_version=policy,
        cache_mode=mode,
        freshness_seconds=freshness,
        idempotency_key=key,
    )


class LlmCachingStrategiesTests(unittest.TestCase):
    def test_exact_cache_hit_skips_provider(self):
        service = LlmCachingService()

        first = service.handle(request(key="k1"))
        second = service.handle(request(key="k2"))

        self.assertEqual(first.status, "cache_miss")
        self.assertEqual(second.status, "cache_hit")
        self.assertEqual(second.strategy, "exact")
        self.assertEqual(service.provider.call_count, 1)

    def test_tenant_isolation_prevents_cache_leakage(self):
        service = LlmCachingService()

        service.handle(request(key="k1", tenant="tenant_a"))
        result = service.handle(request(key="k2", tenant="tenant_b"))

        self.assertEqual(result.status, "cache_miss")
        self.assertEqual(service.provider.call_count, 2)

    def test_policy_version_is_part_of_cache_key(self):
        service = LlmCachingService()

        service.handle(request(key="k1", policy="policy_v1"))
        result = service.handle(request(key="k2", policy="policy_v2"))

        self.assertEqual(result.status, "cache_miss")
        self.assertIn("policy_v2", result.cache_key)

    def test_expired_entry_does_not_hit_cache(self):
        service = LlmCachingService()

        service.handle(request(key="k1", freshness=5))
        service.cache.clock.advance(6)
        result = service.handle(request(key="k2", freshness=5))

        self.assertEqual(result.status, "cache_miss")
        self.assertEqual(service.provider.call_count, 2)

    def test_no_cache_bypasses_read_and_write(self):
        service = LlmCachingService()

        first = service.handle(request(key="k1", mode="no_cache"))
        second = service.handle(request(key="k2", mode="read_write"))

        self.assertEqual(first.status, "cache_bypass")
        self.assertEqual(first.cache_key, None)
        self.assertEqual(second.status, "cache_miss")
        self.assertEqual(len(service.cache.entries), 1)

    def test_semantic_cache_reuses_similar_prompt_inside_same_context(self):
        service = LlmCachingService()

        service.handle(request(key="k1", content="What is Java?", mode="semantic_read_write"))
        result = service.handle(request(key="k2", content="Explain Java", mode="semantic_read_write"))

        self.assertEqual(result.status, "cache_hit")
        self.assertEqual(result.strategy, "semantic")
        self.assertEqual(service.provider.call_count, 1)

    def test_sensitive_prompt_is_not_cached(self):
        service = LlmCachingService()

        first = service.handle(request(key="k1", content="My password is secret"))
        second = service.handle(request(key="k2", content="My password is secret"))

        self.assertEqual(first.status, "cache_bypass")
        self.assertEqual(second.status, "cache_bypass")
        self.assertEqual(len(service.cache.entries), 0)
        self.assertEqual(service.provider.call_count, 2)

    def test_invalidation_by_tag_removes_related_entries(self):
        service = LlmCachingService()
        service.handle(request(key="k1"))

        removed = service.invalidate_by_tag("policy:policy_v1")
        result = service.handle(request(key="k2"))

        self.assertEqual(removed, 1)
        self.assertEqual(result.status, "cache_miss")

    def test_idempotency_replays_without_duplicate_provider_or_audit(self):
        service = LlmCachingService()

        first = service.handle(request(key="same"))
        second = service.handle(request(key="same"))

        self.assertTrue(second.replayed)
        self.assertEqual(second.text, first.text)
        self.assertEqual(service.provider.call_count, 1)
        self.assertEqual(len(service.audit.events), 1)


if __name__ == "__main__":
    unittest.main()
