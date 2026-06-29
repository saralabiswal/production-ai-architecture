# BP-26 Capacity Planning for an AI System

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
| ID | BP-26 |
| Area | Platform Ops |
| Difficulty | Medium |
| Source | `T07b_Technical_Architecture_Blueprints_All22.html` |
| Status | Draft |

## Executive Summary

Capacity planning for AI systems must account for request volume, token throughput, latency-driven concurrency, gateway replicas, provider quotas, and headroom. Planning only by requests per second misses the bottlenecks that are specific to model-serving systems.

Core principle:

> Plan for token throughput and in-flight concurrency, then compare both against gateway capacity and provider quota.

## Core Requirements

- Accept workload forecasts by route or model.
- Include requests per minute, average input/output tokens, peak multiplier, latency target, and headroom.
- Calculate required tokens per minute.
- Calculate required in-flight concurrency.
- Calculate required gateway replicas.
- Validate provider quota.
- Recommend ready, scale gateway, or request provider quota.
- Audit forecast assumptions and recommendation.
- Replay duplicate planning requests without duplicate audit writes.

## Logical Architecture

[Logical architecture diagram](../diagrams/ai-capacity-planning/logical.md)

```text
Workload forecast
  -> Token and concurrency demand
  -> Current capacity pool
  -> Provider quota check
  -> Gateway replica check
  -> Recommended action
  -> Audit
  -> Capacity plan
```

## Runtime Flow

[Runtime sequence diagram](../diagrams/ai-capacity-planning/runtime-sequence.md)

1. Operator submits a workload forecast.
2. Service checks idempotency key.
3. Current route capacity pool is loaded.
4. Calculator computes required tokens per minute.
5. Calculator computes required concurrency.
6. Calculator computes required replicas.
7. Provider quota and gateway capacity are evaluated.
8. Audit records the recommendation.

## Failure Handling

| Failure | Expected Behavior |
| --- | --- |
| Unknown route | Return `policy_denied` |
| Invalid headroom | Return `policy_denied` |
| Provider quota insufficient | Return `capacity_gap` |
| Gateway replicas insufficient | Return `scale_required` |
| Capacity sufficient | Return `ready` |
| Duplicate request | Return prior plan without duplicate audit |

## Security and Governance

- Version forecast assumptions and capacity models.
- Track provider quota limits by model and region.
- Keep scaling recommendations auditable.
- Include failover and retry traffic in forecasts.
- Reconcile forecasts against actual usage.
- Link capacity plans to cost forecasting and operational runbooks.

## Reference Implementation Shape

The runnable reference lab lives in [examples/ai-gateway/labs/bp-26-ai-capacity-planning](../../examples/ai-gateway/labs/bp-26-ai-capacity-planning/).

```text
examples/ai-gateway/labs/bp-26-ai-capacity-planning/
  README.md
  IMPLEMENTATION_GUIDE.md
  PRODUCTION_HARDENING.md
  production_reference.py
  app/
    service.py
    schemas.py
    pools.py
    calculator.py
    audit.py
  tests/
    test_ai_capacity_planning.py
```

## Related Material

- [AI Capacity Planning Lab](../../examples/ai-gateway/labs/bp-26-ai-capacity-planning/)
- [AI Capacity Planning Diagram Package](../diagrams/ai-capacity-planning/)
- [AI Gateway Example](../../examples/ai-gateway/)
