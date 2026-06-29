# Multi-region AI Deployment Implementation Guide

## Author

| Field | Value |
| --- | --- |
| Name | Sarala Biswal |
| Role | Author / Maintainer |
| LinkedIn | https://www.linkedin.com/in/saralabiswal |
| GitHub | https://github.com/saralabiswal |

Use this guide with [MultiRegionDeploymentService.handle()](app/service.py) and [test_multi_region_ai_deployment.py](tests/test_multi_region_ai_deployment.py).

## Mental Model

Multi-region AI routing is a policy-constrained selection problem.

```text
AI request
  -> idempotency check
  -> residency filter
  -> health filter
  -> replication-lag filter
  -> latency selection
  -> regional provider call
  -> audit
```

The lowest-latency region is not always allowed. Residency and freshness rules must filter candidates before latency chooses the winner.

## Main Gates

1. **Idempotency gate**: duplicate keys return the original region decision.
2. **Residency gate**: restricted and regulated data stays in the required residency group.
3. **Failover gate**: general data can fail over cross-region only when allowed.
4. **Health gate**: unhealthy regions are removed.
5. **Replication gate**: stale regions are removed when lag is too high.
6. **Latency gate**: the lowest-latency remaining region is selected.
7. **Audit gate**: region decision and reason codes are recorded.

## File Roles

| File | Role |
| --- | --- |
| `service.py` | Main control flow |
| `residency.py` | Data residency filtering |
| `router.py` | Health, lag, and latency selection |
| `topology.py` | Region state |
| `provider.py` | Regional provider call |
| `audit.py` | Region decision evidence |

## Learning Exercises

1. Add active-active traffic weighting.
2. Add per-tenant allowed regions.
3. Add provider-specific regional availability.
4. Add recovery after region health returns.
5. Add region evacuation and traffic-shift runbooks.
