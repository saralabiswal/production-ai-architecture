# Production Hardening Notes

## Author

| Field | Value |
| --- | --- |
| Name | Sarala Biswal |
| Role | Author / Maintainer |
| LinkedIn | https://www.linkedin.com/in/saralabiswal |
| GitHub | https://github.com/saralabiswal |

This MVP demonstrates cache strategy decisions. A production cache needs stronger controls around privacy, invalidation, correctness, observability, and provider behavior.

Reference code sketch: [production_reference.py](production_reference.py)

## Cache Key Design

- Include tenant, app, route, model, model parameters, policy version, prompt template version, tool version, and data-classification context.
- Hash prompt content rather than exposing raw prompt text in cache keys.
- Keep exact cache and semantic cache keys separate.

## Safety

- Do not cache secrets, credentials, regulated personal data, or user-private content unless the product has explicit approval.
- Add allowlists for cacheable route types.
- Set shorter time-to-live values for volatile or user-specific content.
- Avoid semantic reuse for high-risk workflows.

## Invalidation

- Invalidate by policy version, prompt template version, tenant, model, and retrieval corpus version.
- Support emergency purge.
- Track invalidation evidence.

## Storage

- Use Redis, KeyDB, DynamoDB, OCI NoSQL, or another store with explicit TTL support.
- Encrypt at rest and in transit.
- Separate cache namespaces by environment and tenant.

## Observability

- Track hit rate, semantic hit rate, bypass rate, stale rate, provider calls saved, token cost saved, and incorrect-reuse reports.
