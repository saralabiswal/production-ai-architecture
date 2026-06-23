# Production Hardening Notes

## Author

| Field | Value |
| --- | --- |
| Name | Sarala Biswal |
| Role | Author / Maintainer |
| LinkedIn | https://www.linkedin.com/in/saralabiswal |
| GitHub | https://github.com/saralabiswal |

This MVP demonstrates the core planning math. A production system needs richer forecasts, regional capacity, quota workflows, cost models, and operational feedback loops.

Reference code sketch: [production_reference.py](production_reference.py)

## Forecasting

- Use historical traffic, product launches, seasonality, and incident scenarios.
- Forecast by tenant, app, route, model, region, and priority.
- Plan for P50, P95, and peak burst patterns.

## Capacity

- Separate gateway CPU/memory capacity from provider token quota.
- Include concurrency, connection limits, queue depth, and retry traffic.
- Keep headroom for provider incidents and regional failover.
- Model cache hit rate and fallback behavior.

## Operations

- Automate quota increase requests.
- Tie scaling recommendations to deployment and autoscaling policies.
- Reconcile forecasts with actual usage.
- Alert on capacity burn-down and quota saturation.

## Observability

- Track tokens per minute, requests per minute, concurrency, queue depth, provider quota usage, replica saturation, and forecast error.
