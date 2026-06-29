# BP-17 Implement Caching Strategies for LLM Applications

## Author

| Field | Value |
| --- | --- |
| Name | Sarala Biswal |
| Role | Author / Maintainer |
| LinkedIn | https://www.linkedin.com/in/saralabiswal |
| GitHub | https://github.com/saralabiswal |

## Metadata

| Field | Value |
| --- | --- |
| ID | BP-17 |
| Area | Platform Ops |
| Difficulty | Medium |
| Source | `T07b_Technical_Architecture_Blueprints_All22.html` |
| Status | Draft |

## Executive Summary

LLM caching reduces latency, provider load, and cost by reusing prior model responses. The architecture challenge is controlled reuse: the cache must not cross tenant, app, model, policy, prompt-template, freshness, or sensitivity boundaries.

Core principle:

> Cache reuse is a policy decision, not just a key lookup.

## Core Requirements

- Support exact prompt caching.
- Support semantic-style caching only for approved low-risk routes.
- Include tenant, app, model, policy version, and prompt fingerprint in cache boundaries.
- Apply time-to-live expiry.
- Bypass cache for sensitive or explicitly no-cache requests.
- Store only eligible provider responses.
- Invalidate by policy, tenant, model, route, or prompt-template tags.
- Audit hits, misses, bypasses, invalidations, and replays.
- Replay duplicate requests without duplicate provider calls or audit writes.

## Logical Architecture

[Logical architecture diagram](../diagrams/llm-caching-strategies/logical.md)

```text
Gateway request
  -> Idempotency check
  -> Cache policy
  -> Exact cache lookup
  -> Semantic cache lookup
  -> Provider on miss
  -> Eligible cache write
  -> Audit
  -> Stable cache response
```

## Runtime Flow

[Runtime sequence diagram](../diagrams/llm-caching-strategies/runtime-sequence.md)

1. Client submits a gateway request.
2. Service checks idempotency key.
3. Cache policy validates mode, freshness, and context.
4. Sensitive or no-cache requests bypass reads and writes.
5. Exact lookup checks same prompt and same control context.
6. Optional semantic lookup checks similar prompt inside the same control context.
7. Provider is called on miss or bypass.
8. Eligible responses are stored with TTL and invalidation tags.
9. Audit records the terminal cache outcome.

## Failure Handling

| Failure | Expected Behavior |
| --- | --- |
| Invalid cache mode | Return `policy_denied` |
| Missing tenant/app/model | Return `policy_denied` |
| Sensitive prompt | Call provider, but do not cache |
| Expired entry | Treat as cache miss |
| Policy version changed | Miss old entry because key changed |
| Duplicate request | Return stored idempotency result |

## Security and Governance

- Never reuse cache entries across tenants, apps, policies, or models.
- Keep sensitive prompts and responses out of cache unless explicitly approved.
- Store hashes in keys instead of raw prompt text.
- Use short time-to-live values for volatile or user-specific content.
- Keep semantic caching disabled for high-risk workflows by default.
- Maintain emergency invalidation and purge paths.

## Reference Implementation Shape

The runnable reference lab lives in [examples/ai-gateway/labs/bp-17-llm-caching-strategies](../../examples/ai-gateway/labs/bp-17-llm-caching-strategies/).

```text
examples/ai-gateway/labs/bp-17-llm-caching-strategies/
  README.md
  IMPLEMENTATION_GUIDE.md
  PRODUCTION_HARDENING.md
  production_reference.py
  app/
    service.py
    schemas.py
    normalizer.py
    policy.py
    cache_store.py
    provider.py
    audit.py
  tests/
    test_llm_caching_strategies.py
```

## Related Material

- [LLM Caching Strategies Lab](../../examples/ai-gateway/labs/bp-17-llm-caching-strategies/)
- [LLM Caching Strategies Diagram Package](../diagrams/llm-caching-strategies/)
- [AI Gateway Example](../../examples/ai-gateway/)
