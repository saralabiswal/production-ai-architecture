# Production Hardening Notes

## Author

| Field | Value |
| --- | --- |
| Name | Sarala Biswal |
| Role | Author / Maintainer |
| LinkedIn | https://www.linkedin.com/in/saralabiswal |
| GitHub | https://github.com/saralabiswal |

This MVP demonstrates availability control flow. A production system needs stronger topology management, health checks, data replication, traffic shifting, observability, and incident response.

Reference code sketch: [production_reference.py](production_reference.py)

## Topology

- Run gateway instances across zones and, for critical systems, across regions.
- Use load balancers with health checks and connection draining.
- Keep control-plane configuration replicated and versioned.
- Avoid single points of failure in policy, identity, audit, and provider routing.

## Fault Tolerance

- Fail closed when identity or policy state is unavailable.
- Degrade when telemetry, analytics, or optional enrichment is unavailable.
- Use retries, hedging, and circuit breakers with strict budgets.
- Protect downstream providers from retry storms.

## Data and Idempotency

- Store idempotency state in durable replicated storage.
- Design write paths for at-least-once and exactly-once where required.
- Reconcile audit streams after outages.

## Observability

- Track availability, error budget burn, dependency health, failover count, degraded response rate, retry rate, and regional traffic shift.
