# LLM Caching Strategies Lab

## Author

| Field | Value |
| --- | --- |
| Name | Sarala Biswal |
| Role | Author / Maintainer |
| LinkedIn | https://www.linkedin.com/in/saralabiswal |
| GitHub | https://github.com/saralabiswal |

Status: MVP

This lab implements a small cache-aware gateway workflow for blueprint `BP-17`.

It focuses on when a Large Language Model response can be reused safely, and when the gateway must call the provider again.

## What It Demonstrates

- exact prompt cache keys
- semantic-style cache lookup
- tenant, app, model, and policy-version isolation
- time-to-live expiry
- explicit no-cache bypass
- sensitive prompt bypass
- tag-based invalidation
- audit events
- idempotent replay before duplicate provider calls or audit writes

## Module Map

```text
app/
  service.py       cache-aware gateway orchestration
  schemas.py       request, cache entry, response, and audit dataclasses
  normalizer.py    prompt canonicalization, fingerprints, and semantic terms
  policy.py        cache mode and sensitive prompt policy
  cache_store.py   exact cache, semantic lookup, clock, and invalidation
  provider.py      deterministic provider boundary
  audit.py         terminal cache events
tests/
  test_llm_caching_strategies.py
```

## Run Tests

```bash
python3 -m unittest discover -s examples/ai-gateway/labs/bp-17-llm-caching-strategies/tests
```

Expected:

```text
Ran 9 tests
OK
```

## Related

- [Implementation Guide](IMPLEMENTATION_GUIDE.md)
- [Production Hardening](PRODUCTION_HARDENING.md)
- [Diagram Viewer](../../../../docs/diagrams/llm-caching-strategies/diagrams.html)
- [Blueprint BP-17](../../../../docs/blueprints/bp-17-llm-caching-strategies.md)
