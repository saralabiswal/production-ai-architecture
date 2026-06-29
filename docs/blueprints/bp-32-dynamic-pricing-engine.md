# BP-32 AI Dynamic Pricing Engine

## Author

| Field | Value |
| --- | --- |
| Name | Sarala Biswal |
| Role | Author / Maintainer |
| LinkedIn | https://www.linkedin.com/in/saralabiswal |
| GitHub | https://github.com/saralabiswal |

## Metadata

| Field | Value |
| --- | --- |
| ID | BP-32 |
| Area | Governance |
| Difficulty | Hard |
| Source | `T07b_Technical_Architecture_Blueprints_All22.html` |
| Status | Draft |

## Executive Summary

A dynamic pricing engine recommends product prices from demand, inventory, cost, competitor, and segment signals. The hard part is not only computing a price. The hard part is making sure price changes remain explainable, fair, profitable, reviewable, and auditable.

Core principle:

> The model proposes a price, but deterministic policy decides whether that price can be used.

## Core Requirements

- Accept product, tenant, cost, current price, demand, inventory, competitor, segment, and idempotency inputs.
- Produce a raw price recommendation with reason codes.
- Enforce minimum margin.
- Route protected-segment increases to human review.
- Cap and review large price changes.
- Return approved, denied, or needs-review decisions.
- Audit terminal status and reason codes.
- Replay duplicate requests without duplicate review packets or audit writes.

## Logical Architecture

[Logical architecture diagram](../diagrams/dynamic-pricing-engine/logical.md)

```text
Pricing request
  -> Price recommendation
  -> Margin and fairness guardrails
  -> Human review if needed
  -> Audit
  -> Pricing decision
```

## Runtime Flow

[Runtime sequence diagram](../diagrams/dynamic-pricing-engine/runtime-sequence.md)

1. Client submits a pricing request.
2. Service checks the idempotency key.
3. Recommender proposes a raw price.
4. Guardrails evaluate margin, protected segment, and change size.
5. Sensitive decisions are routed to human review.
6. Audit records final status and reason codes.
7. Duplicate requests return the original decision as replayed.

## Failure Handling

| Failure | Expected Behavior |
| --- | --- |
| Below required margin | Return `policy_denied` |
| Protected-segment increase | Return `needs_review` |
| Large price movement | Return `needs_review` with capped price |
| Normal recommendation | Return `approved` |
| Duplicate request | Return prior result without duplicate review or audit |

## Security and Governance

- Separate pricing models from policy enforcement.
- Version model, feature, and policy artifacts.
- Preserve proposed price, approved price, reason codes, and policy version.
- Review sensitive segment and high-impact price changes.
- Monitor pricing outcomes by segment, geography, product category, and channel.
- Keep pricing audit evidence immutable for investigation.

## Reference Implementation Shape

The runnable reference lab lives in [examples/governance-moderation/labs/bp-32-dynamic-pricing-engine](../../examples/governance-moderation/labs/bp-32-dynamic-pricing-engine/).

```text
examples/governance-moderation/labs/bp-32-dynamic-pricing-engine/
  README.md
  IMPLEMENTATION_GUIDE.md
  PRODUCTION_HARDENING.md
  production_reference.py
  app/
    service.py
    schemas.py
    recommender.py
    guardrails.py
    review.py
    audit.py
  tests/
    test_dynamic_pricing_engine.py
```

## Related Material

- [Dynamic Pricing Engine Lab](../../examples/governance-moderation/labs/bp-32-dynamic-pricing-engine/)
- [Dynamic Pricing Engine Diagram Package](../diagrams/dynamic-pricing-engine/)
- [Governance Moderation Example](../../examples/governance-moderation/)
