# Graceful Degradation Implementation Guide

## Author

| Field | Value |
| --- | --- |
| Name | Sarala Biswal |
| Role | Author / Maintainer |
| LinkedIn | https://www.linkedin.com/in/saralabiswal |
| GitHub | https://github.com/saralabiswal |

Use this guide with [GracefulDegradationService.handle()](app/service.py) and [test_graceful_degradation.py](tests/test_graceful_degradation.py).

## Mental Model

Graceful degradation is a planned fallback ladder for model unavailability.

```text
Request
  -> idempotency check
  -> model call
  -> cached response fallback
  -> template fallback
  -> human review fallback
  -> unavailable if no fallback is allowed
  -> audit
```

The system should be honest about degraded output. A cached or template response is useful, but it is not the same as a fresh model response.

## Fallback Ladder

| Step | Source | When Used |
| --- | --- | --- |
| 1 | Model | Model is available |
| 2 | Cache | Model unavailable, cached response allowed, freshness not required |
| 3 | Human review | Request is high risk |
| 4 | Template | Low-risk request, template allowed, freshness not required |
| 5 | Unavailable | No approved fallback exists |

## Main Gates

1. **Idempotency gate**: duplicate keys reuse the same terminal decision.
2. **Model gate**: normal path returns completed and updates cache.
3. **Freshness gate**: strict freshness disables cache and template fallback.
4. **Risk gate**: high-risk requests queue review instead of weak final output.
5. **Template gate**: low-risk requests can receive a bounded template response.
6. **Unavailable gate**: no allowed fallback returns a clear unavailable status.
7. **Audit gate**: every fallback decision is recorded.

## File Roles

| File | Role |
| --- | --- |
| `service.py` | Main fallback ladder |
| `model.py` | Model availability simulation |
| `cache.py` | Last-known-good response fallback |
| `template.py` | Safe bounded fallback |
| `review.py` | High-risk review queue |
| `audit.py` | Degradation evidence |

## Learning Exercises

1. Add smaller-model fallback before cache.
2. Add stale-while-revalidate.
3. Add per-route fallback policy.
4. Add user-facing degraded banners.
5. Add recovery metrics after model availability returns.
