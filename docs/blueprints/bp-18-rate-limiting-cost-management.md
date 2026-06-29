# BP-18 Design Rate Limiting and Cost Management for AI APIs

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
| ID | BP-18 |
| Area | Platform Ops |
| Difficulty | Medium |
| Source | `T07b_Technical_Architecture_Blueprints_All22.html` |
| Status | Draft |

## Executive Summary

Rate limiting and cost management protect an AI platform from bursts, runaway spend, and unfair tenant usage. The gateway should decide whether a request can proceed before calling an expensive model provider.

Core principle:

> Model access should be rate-limited and budget-reserved before provider latency and cost are incurred.

## Core Requirements

- Load tenant plans with request limits, daily budgets, allowed models, and pricing.
- Apply rate limits by tenant and optionally by app, user, route, and model.
- Estimate input tokens, output tokens, and request cost before provider access.
- Reserve budget before the provider call.
- Return explicit statuses for allowed, throttled, budget-denied, and policy-denied requests.
- Reconcile estimated cost with actual usage after provider completion in production.
- Audit all terminal decisions.
- Replay duplicate requests without duplicate reservations or audit writes.

## Logical Architecture

[Logical architecture diagram](../diagrams/rate-limiting-cost-management/logical.md)

```text
AI API request
  -> Idempotency check
  -> Tenant plan
  -> Rate limit gate
  -> Cost estimate
  -> Budget reservation
  -> Audit
  -> Usage decision
```

## Runtime Flow

[Runtime sequence diagram](../diagrams/rate-limiting-cost-management/runtime-sequence.md)

1. Client submits an AI API request.
2. Service checks idempotency key.
3. Tenant plan is loaded.
4. Unknown tenants or unpriced models are denied.
5. Rate limiter reserves capacity in the current window.
6. Cost estimator calculates estimated spend.
7. Budget ledger reserves spend.
8. Service returns allowed, rate-limited, budget-denied, or policy-denied.
9. Audit records the terminal decision.

## Failure Handling

| Failure | Expected Behavior |
| --- | --- |
| Unknown tenant | Return `policy_denied` |
| Unpriced model | Return `policy_denied` |
| Request rate exceeded | Return `rate_limited` |
| Budget exceeded | Return `budget_denied` |
| Budget nearly exhausted | Allow but return warning reason code |
| Duplicate idempotency key | Return prior decision without duplicate reservation |

## Security and Governance

- Keep tenant plan changes versioned and auditable.
- Use atomic distributed counters and budget reservations.
- Apply limits at tenant, app, user, route, and model dimensions.
- Separate soft warning thresholds from hard denial thresholds.
- Reconcile provider actual usage against estimates.
- Surface usage metrics to platform operations and finance teams.

## Reference Implementation Shape

The runnable reference lab lives in [examples/ai-gateway/labs/bp-18-rate-limiting-cost-management](../../examples/ai-gateway/labs/bp-18-rate-limiting-cost-management/).

```text
examples/ai-gateway/labs/bp-18-rate-limiting-cost-management/
  README.md
  IMPLEMENTATION_GUIDE.md
  PRODUCTION_HARDENING.md
  production_reference.py
  app/
    service.py
    schemas.py
    plans.py
    rate_limit.py
    cost.py
    budget.py
    audit.py
  tests/
    test_rate_limiting_cost_management.py
```

## Related Material

- [Rate Limiting and Cost Management Lab](../../examples/ai-gateway/labs/bp-18-rate-limiting-cost-management/)
- [Rate Limiting and Cost Management Diagram Package](../diagrams/rate-limiting-cost-management/)
- [AI Gateway Example](../../examples/ai-gateway/)
