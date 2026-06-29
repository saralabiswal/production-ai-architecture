# High Availability and Fault Tolerance Implementation Guide

## Author

| Field | Value |
| --- | --- |
| Name | Sarala Biswal |
| Role | Author / Maintainer |
| LinkedIn | https://www.linkedin.com/in/saralabiswal |
| GitHub | https://github.com/saralabiswal |

Use this guide with [HighAvailabilityService.handle()](app/service.py) and [test_high_availability_fault_tolerance.py](tests/test_high_availability_fault_tolerance.py).

## Mental Model

High availability keeps the AI control plane serving when individual instances or noncritical dependencies fail. Fault tolerance is the set of decisions that decides whether to retry, degrade, or fail closed.

```text
AI gateway request
  -> idempotency check
  -> critical dependency check
  -> noncritical dependency check
  -> healthy instance selection
  -> retry another instance if one fails
  -> audit
```

## Critical vs Noncritical

| Dependency Type | Example | Behavior |
| --- | --- | --- |
| Critical | policy store | fail closed |
| Noncritical | metrics sink | serve degraded |

The lab keeps this distinction explicit because production outages often become worse when every dependency is treated as critical.

## Main Gates

1. **Idempotency gate**: duplicate keys return the original availability decision.
2. **Critical dependency gate**: fail closed when policy cannot be trusted.
3. **Noncritical dependency gate**: serve but mark the response degraded.
4. **Instance selection gate**: choose a healthy gateway instance.
5. **Retry gate**: if one instance fails mid-request, try another.
6. **Exhaustion gate**: return unavailable when no healthy instance can serve.
7. **Audit gate**: record attempts and terminal status.

## File Roles

| File | Role |
| --- | --- |
| `service.py` | Main control flow |
| `topology.py` | Instance and dependency health |
| `balancer.py` | Healthy instance selection |
| `worker.py` | Instance execution and failure simulation |
| `audit.py` | Availability evidence |

## Learning Exercises

1. Add active-active region selection.
2. Add request hedging after a latency threshold.
3. Add health recovery and cooldown.
4. Add priority queues during partial outages.
5. Add service-level objective metrics.
