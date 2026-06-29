# Production Hardening Notes

## Author

| Field | Value |
| --- | --- |
| Name | Sarala Biswal |
| Role | Author / Maintainer |
| LinkedIn | https://www.linkedin.com/in/saralabiswal |
| GitHub | https://github.com/saralabiswal |

This MVP demonstrates pre-provider rate and budget controls. A production system needs stronger distributed counters, pricing, reconciliation, and operational controls.

Reference code sketch: [production_reference.py](production_reference.py)

## Rate Limiting

- Use distributed counters such as Redis, DynamoDB conditional writes, OCI NoSQL, or a gateway-native limiter.
- Support tenant, app, user, route, model, and priority dimensions.
- Combine burst and sustained limits.
- Return retry metadata to callers.

## Cost Management

- Use provider-specific tokenizers and pricing tables.
- Estimate before the call and reconcile with actual usage after the call.
- Reserve budget before the provider call to avoid race conditions.
- Support hard limits, soft warnings, and approval workflows.

## Governance

- Version pricing tables and tenant plans.
- Audit every denied, throttled, allowed, and reconciled request.
- Support emergency tenant shutdown and temporary limit increases.
- Keep finance and platform operations dashboards aligned.

## Observability

- Track request rate, throttle rate, budget denial rate, estimated spend, actual spend, reservation drift, top tenants, and top routes.
