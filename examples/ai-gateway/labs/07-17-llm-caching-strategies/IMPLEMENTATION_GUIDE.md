# LLM Caching Strategies Implementation Guide

## Author

| Field | Value |
| --- | --- |
| Name | Sarala Biswal |
| Role | Author / Maintainer |
| LinkedIn | https://www.linkedin.com/in/saralabiswal |
| GitHub | https://github.com/saralabiswal |

Use this guide with [LlmCachingService.handle()](app/service.py) and [test_llm_caching_strategies.py](tests/test_llm_caching_strategies.py).

## Mental Model

An LLM cache is not just a key-value store. It is a controlled reuse layer around model calls.

```text
Gateway request
  -> idempotency check
  -> cache policy
  -> exact cache lookup
  -> optional semantic lookup
  -> provider call on miss
  -> cache write if eligible
  -> audit
```

## Cache Boundaries

The cache key includes:

- tenant ID
- app ID
- model
- policy version
- prompt fingerprint

This prevents a response from one tenant, application, model, or policy context from being reused in another context.

## Strategy Types

| Strategy | What It Means |
| --- | --- |
| Exact cache | Same normalized prompt and same control context |
| Semantic cache | Similar prompt and same control context |
| Write-only | Skip reads, but store the provider response for later |
| No-cache | Skip reads and writes |
| Sensitive bypass | Call provider, but do not store the response |

## Main Gates

1. **Idempotency gate**: duplicate request keys return the original result.
2. **Policy gate**: invalid modes or missing context are denied.
3. **Bypass gate**: no-cache and sensitive prompts skip cache reads/writes.
4. **Exact cache gate**: exact prompt reuse is tried first.
5. **Semantic cache gate**: similar prompt reuse is allowed only inside the same context.
6. **Freshness gate**: expired entries are ignored.
7. **Audit gate**: every terminal cache outcome is recorded.

## File Roles

| File | Role |
| --- | --- |
| `service.py` | Main control flow |
| `normalizer.py` | Prompt fingerprints and semantic terms |
| `cache_store.py` | Exact lookup, semantic lookup, TTL, invalidation |
| `policy.py` | Cache mode and sensitive prompt policy |
| `provider.py` | Deterministic provider call counter |
| `audit.py` | Cache evidence record |

## Learning Exercises

1. Add user-role or data-classification fields to the cache key.
2. Add stale-while-revalidate behavior.
3. Add negative caching for provider errors.
4. Replace semantic token overlap with vector similarity.
5. Add cache metrics such as hit rate, bypass rate, and saved tokens.
