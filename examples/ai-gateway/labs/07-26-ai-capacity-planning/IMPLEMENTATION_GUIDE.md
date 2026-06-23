# AI Capacity Planning Implementation Guide

## Author

| Field | Value |
| --- | --- |
| Name | Sarala Biswal |
| Role | Author / Maintainer |
| LinkedIn | https://www.linkedin.com/in/saralabiswal |
| GitHub | https://github.com/saralabiswal |

Use this guide with [CapacityPlanningService.plan()](app/service.py) and [test_ai_capacity_planning.py](tests/test_ai_capacity_planning.py).

## Mental Model

Capacity planning turns product traffic forecasts into concrete platform requirements.

```text
Workload forecast
  -> peak requests
  -> required tokens per minute
  -> required concurrency
  -> required gateway replicas
  -> provider quota check
  -> recommended action
  -> audit
```

Both token throughput and concurrency matter. A small-token workload can still need more replicas if requests stay in flight for a long time.

## Main Gates

1. **Idempotency gate**: duplicate keys return the same plan.
2. **Route gate**: unknown route plans are denied.
3. **Token gate**: forecast is converted to required tokens per minute.
4. **Concurrency gate**: peak requests and latency target become in-flight demand.
5. **Provider quota gate**: provider token quota must cover demand.
6. **Gateway capacity gate**: current replicas must cover token and concurrency demand.
7. **Audit gate**: the capacity recommendation is recorded.

## File Roles

| File | Role |
| --- | --- |
| `service.py` | Main control flow |
| `calculator.py` | Capacity math |
| `pools.py` | Current capacity and quota |
| `schemas.py` | Forecast and plan contracts |
| `audit.py` | Planning evidence |

## Learning Exercises

1. Add separate input and output token provider quotas.
2. Add region-level capacity planning.
3. Add percentile latency targets.
4. Add reserved capacity versus on-demand capacity.
5. Add cost forecast by provider and model.
