# Production Hardening Notes

## Author

| Field | Value |
| --- | --- |
| Name | Sarala Biswal |
| Role | Author / Maintainer |
| LinkedIn | https://www.linkedin.com/in/saralabiswal |
| GitHub | https://github.com/saralabiswal |

This MVP demonstrates product search control flow. A production system needs stronger retrieval, ranking governance, freshness, personalization, and marketplace controls.

Reference code sketch: [production_reference.py](production_reference.py)

## Retrieval

- Use hybrid lexical and vector search.
- Keep product, inventory, pricing, and promotion indexes fresh.
- Store source fields used for answer grounding.
- Support faceted filters and regional inventory.

## Ranking

- Separate relevance, personalization, business rules, and sponsored placement.
- Disclose sponsored or promoted products.
- Prevent unsafe or unfair ranking policies.
- Evaluate ranking quality with offline and online metrics.

## Answer Grounding

- Generate only from selected product evidence.
- Never invent price, availability, compatibility, or warranty details.
- Include product IDs or trace IDs for auditability.

## Observability

- Track zero-result rate, no-in-stock rate, search latency, click-through rate, conversion rate, ranking overrides, and complaint signals.
