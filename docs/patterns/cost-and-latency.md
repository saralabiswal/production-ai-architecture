# Cost and Latency Management

## Author

| Field | Value |
| --- | --- |
| Name | Sarala Biswal |
| Role | Author / Maintainer |
| LinkedIn | https://www.linkedin.com/in/saralabiswal |
| GitHub | https://github.com/saralabiswal |

AI systems need explicit controls for latency, quality, and spend.

## Responsibilities

- Model routing by risk and quality tier
- Prompt caching
- Response caching
- Embedding cache
- Request budgets
- Tenant quotas
- Async workflow routing
- Batch execution
- Early exits
- Degraded responses

## Used By

- `BP-16` Latency vs quality
- `BP-17` Caching
- `BP-18` Rate limiting and cost management
- `BP-26` Capacity planning

## Reference Implementation

The runnable implementation for `BP-16` lives in:

[examples/ai-gateway/labs/bp-16-latency-vs-quality](../../examples/ai-gateway/labs/bp-16-latency-vs-quality/)
