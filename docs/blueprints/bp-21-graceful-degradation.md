# BP-21 Design Graceful Degradation When the Model Is Unavailable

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
| ID | BP-21 |
| Area | Platform Ops |
| Difficulty | Medium |
| Source | `T07b_Technical_Architecture_Blueprints_All22.html` |
| Status | Draft |

## Executive Summary

Graceful degradation lets an AI product remain useful when the preferred model is unavailable. The design must be honest about degraded output and must avoid weak fallbacks for high-risk requests.

Core principle:

> Degraded output is allowed only when policy says it is acceptable, and the source must be visible to callers.

## Core Requirements

- Try the preferred model first.
- Use cached response only when freshness requirements allow it.
- Use bounded template fallback only for low-risk tasks.
- Queue high-risk requests for human review when the model is unavailable.
- Return unavailable when no approved fallback exists.
- Expose response source: model, cache, template, human review, or none.
- Audit fallback decision and reason codes.
- Replay duplicate requests without duplicate review tickets or audit writes.

## Logical Architecture

[Logical architecture diagram](../diagrams/graceful-degradation/logical.md)

```text
Request
  -> Preferred model
  -> Cached fallback
  -> Risk review gate
  -> Template or human-review fallback
  -> Audit
  -> Completed/degraded/queued/unavailable response
```

## Runtime Flow

[Runtime sequence diagram](../diagrams/graceful-degradation/runtime-sequence.md)

1. Client submits a request.
2. Service checks idempotency key.
3. Service calls the preferred model.
4. Successful model output updates last-known-good cache.
5. If the model is unavailable, cache fallback is tried when allowed.
6. High-risk requests are queued for review.
7. Low-risk requests can receive a template response.
8. If no fallback is allowed, service returns unavailable.
9. Audit records source and reason codes.

## Failure Handling

| Failure | Expected Behavior |
| --- | --- |
| Model unavailable with cache | Return degraded cache response |
| Model unavailable without cache | Try review or template fallback |
| High-risk request | Queue human review |
| Fresh response required | Do not use cache or template |
| No approved fallback | Return `unavailable` |
| Duplicate request | Return prior response without duplicate ticket |

## Security and Governance

- Do not use weak fallbacks for regulated or high-risk workflows.
- Make degraded status visible in APIs and user interfaces.
- Keep templates policy-reviewed and bounded.
- Avoid serving stale cached content when freshness is required.
- Track fallback rates and review queue growth as operational signals.

## Reference Implementation Shape

The runnable reference lab lives in [examples/ai-gateway/labs/bp-21-graceful-degradation](../../examples/ai-gateway/labs/bp-21-graceful-degradation/).

```text
examples/ai-gateway/labs/bp-21-graceful-degradation/
  README.md
  IMPLEMENTATION_GUIDE.md
  PRODUCTION_HARDENING.md
  production_reference.py
  app/
    service.py
    schemas.py
    model.py
    cache.py
    template.py
    review.py
    audit.py
  tests/
    test_graceful_degradation.py
```

## Related Material

- [Graceful Degradation Lab](../../examples/ai-gateway/labs/bp-21-graceful-degradation/)
- [Graceful Degradation Diagram Package](../diagrams/graceful-degradation/)
- [AI Gateway Example](../../examples/ai-gateway/)
