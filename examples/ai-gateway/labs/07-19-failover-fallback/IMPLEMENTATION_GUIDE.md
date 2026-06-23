# Failover and Fallback Implementation Guide

## Author

| Field | Value |
| --- | --- |
| Name | Sarala Biswal |
| Role | Author / Maintainer |
| LinkedIn | https://www.linkedin.com/in/saralabiswal |
| GitHub | https://github.com/saralabiswal |

Use this guide with [FailoverFallbackService.handle()](app/service.py) and [test_failover_fallback.py](tests/test_failover_fallback.py).

## Mental Model

Failover is the control loop that keeps a model request from failing immediately when the primary provider is unavailable. Fallback is the planned alternate route.

```text
Model request
  -> idempotency check
  -> primary route lookup
  -> provider health check
  -> primary provider call
  -> fallback route if allowed
  -> audit
```

## Key Distinctions

| Concept | Meaning |
| --- | --- |
| Retry | Try the same route again |
| Failover | Move traffic away from a failed provider |
| Fallback | Use a configured alternate route |
| Degradation | Return a lower-quality or alternate result instead of failing |
| Circuit breaker | Skip a provider after repeated failures |

## Main Gates

1. **Idempotency gate**: duplicate keys return the original routing decision.
2. **Route gate**: unknown routes are denied.
3. **Health gate**: unhealthy or circuit-open providers are skipped.
4. **Primary call gate**: primary provider succeeds or records failure.
5. **Degradation gate**: fallback is used only when degraded output is allowed.
6. **Fallback gate**: fallback route succeeds or all routes fail.
7. **Audit gate**: every attempt and terminal outcome is recorded.

## File Roles

| File | Role |
| --- | --- |
| `service.py` | Main control flow |
| `config.py` | Primary and fallback routes |
| `health.py` | Health and circuit-breaker state |
| `provider.py` | Provider success/failure adapter |
| `audit.py` | Routing evidence |
| `schemas.py` | Typed contracts |

## Learning Exercises

1. Add one retry before fallback.
2. Add timeout budgets per route.
3. Add fallback to cached response when all providers fail.
4. Add provider health recovery after a cooldown.
5. Add per-route fallback policies by task risk.
