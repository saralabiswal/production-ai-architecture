# Dynamic Pricing Engine Lab

## Author

| Field | Value |
| --- | --- |
| Name | Sarala Biswal |
| Role | Author / Maintainer |
| LinkedIn | https://www.linkedin.com/in/saralabiswal |
| GitHub | https://github.com/saralabiswal |

Status: MVP

This lab implements a governed dynamic pricing workflow for blueprint `BP-32`.

It demonstrates recommendation, business guardrails, fairness-sensitive review routing, audit, and idempotency.

## What It Demonstrates

- demand and inventory based price recommendation
- competitor-price adjustment
- minimum margin enforcement
- protected-segment review routing
- large-price-change caps
- human review packets
- audit events
- idempotent replay before duplicate review or audit writes

## Module Map

```text
app/
  service.py       dynamic pricing orchestration
  schemas.py       request, recommendation, decision, review, and audit dataclasses
  recommender.py   deterministic pricing recommendation model
  guardrails.py    margin, fairness, and large-change controls
  review.py        human-review queue
  audit.py         terminal decision evidence
tests/
  test_dynamic_pricing_engine.py
```

## Run Tests

```bash
python3 -m unittest discover -s examples/governance-moderation/labs/bp-32-dynamic-pricing-engine/tests
```

Expected:

```text
Ran 7 tests
OK
```

## Related

- [Implementation Guide](IMPLEMENTATION_GUIDE.md)
- [Production Hardening](PRODUCTION_HARDENING.md)
- [Diagram Viewer](../../../../docs/diagrams/dynamic-pricing-engine/diagrams.html)
- [Blueprint BP-32](../../../../docs/blueprints/bp-32-dynamic-pricing-engine.md)
