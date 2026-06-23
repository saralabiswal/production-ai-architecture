# Production Hardening Notes

## Author

| Field | Value |
| --- | --- |
| Name | Sarala Biswal |
| Role | Author / Maintainer |
| LinkedIn | https://www.linkedin.com/in/saralabiswal |
| GitHub | https://github.com/saralabiswal |

This MVP demonstrates provider failover control flow. A production system needs stronger health checks, timeout budgets, routing policy, observability, and recovery behavior.

Reference code sketch: [production_reference.py](production_reference.py)

## Health and Circuit Breaking

- Use active health checks and passive error-rate signals.
- Open circuits on timeout/error thresholds and half-open them after cooldown.
- Track provider health by region, model, route, and tenant.
- Avoid retry storms by using jitter and retry budgets.

## Fallback Policy

- Define which routes may degrade.
- Use smaller model, alternate provider, cached response, async queue, or human review as fallback options.
- Avoid fallback for high-risk workflows when quality or compliance would be compromised.
- Make degraded status visible to callers.

## Timeouts

- Give each stage a budget: routing, provider call, fallback, validation, audit.
- Do not let retries consume the whole user-facing latency budget.

## Observability

- Track provider error rate, timeout rate, circuit-open rate, fallback rate, degraded response rate, recovery time, and all-routes-failed rate.
