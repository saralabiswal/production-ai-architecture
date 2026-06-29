# BP-19 Handle Failover and Fallback Strategies for AI Systems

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
| ID | BP-19 |
| Area | Platform Ops |
| Difficulty | Medium |
| Source | `T07b_Technical_Architecture_Blueprints_All22.html` |
| Status | Draft |

## Executive Summary

AI systems depend on providers, models, regions, and network paths that can fail. Failover and fallback strategies keep user-facing workflows available by moving traffic away from failed providers or returning an approved degraded result.

Core principle:

> Fallback must be planned, policy-controlled, observable, and visible to callers.

## Core Requirements

- Configure primary and fallback routes.
- Check provider health before calling a route.
- Track provider failures and open circuits after repeated failures.
- Support degraded responses only when the request allows them.
- Return clear terminal statuses: completed, degraded, provider failed, or policy denied.
- Record every provider attempt.
- Audit terminal route decisions.
- Replay duplicate requests without duplicate provider calls or audit writes.

## Logical Architecture

[Logical architecture diagram](../diagrams/failover-fallback/logical.md)

```text
Model request
  -> Primary route
  -> Provider health
  -> Primary provider call
  -> Degradation policy
  -> Fallback route
  -> Audit
  -> Completed/degraded response
```

## Runtime Flow

[Runtime sequence diagram](../diagrams/failover-fallback/runtime-sequence.md)

1. Client submits a model request.
2. Service checks idempotency key.
3. Route table resolves the primary route.
4. Health service decides whether the primary provider can be called.
5. Primary provider succeeds, fails, or is skipped.
6. If degradation is allowed, service resolves fallback route.
7. Fallback provider succeeds or all routes fail.
8. Audit records every attempt and terminal outcome.

## Failure Handling

| Failure | Expected Behavior |
| --- | --- |
| Unknown route | Return `policy_denied` |
| Primary provider unhealthy | Skip primary and try fallback if allowed |
| Primary provider fails | Record failure and try fallback if allowed |
| Degraded output disallowed | Return `provider_failed` |
| No fallback configured | Return `provider_failed` |
| Fallback also fails | Return `provider_failed` with all attempts |
| Duplicate request | Return prior response without duplicate provider calls |

## Security and Governance

- Define which workflows may degrade and which must fail closed.
- Make degraded output visible to applications and audit.
- Keep fallback routes compatible with tenant policy, data region, and model allowlists.
- Use circuit breakers to avoid repeated calls to unhealthy providers.
- Avoid retry storms by using retry budgets and jitter.
- Track provider health by route, model, region, and tenant.

## Reference Implementation Shape

The runnable reference lab lives in [examples/ai-gateway/labs/bp-19-failover-fallback](../../examples/ai-gateway/labs/bp-19-failover-fallback/).

```text
examples/ai-gateway/labs/bp-19-failover-fallback/
  README.md
  IMPLEMENTATION_GUIDE.md
  PRODUCTION_HARDENING.md
  production_reference.py
  app/
    service.py
    schemas.py
    config.py
    health.py
    provider.py
    audit.py
  tests/
    test_failover_fallback.py
```

## Related Material

- [Failover and Fallback Lab](../../examples/ai-gateway/labs/bp-19-failover-fallback/)
- [Failover and Fallback Diagram Package](../diagrams/failover-fallback/)
- [AI Gateway Example](../../examples/ai-gateway/)
