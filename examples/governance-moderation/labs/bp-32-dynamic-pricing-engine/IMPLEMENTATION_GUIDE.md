# Dynamic Pricing Engine Implementation Guide

## Author

| Field | Value |
| --- | --- |
| Name | Sarala Biswal |
| Role | Author / Maintainer |
| LinkedIn | https://www.linkedin.com/in/saralabiswal |
| GitHub | https://github.com/saralabiswal |

Use this guide with [DynamicPricingService.price()](app/service.py) and [test_dynamic_pricing_engine.py](tests/test_dynamic_pricing_engine.py).

## Mental Model

Dynamic pricing is not just a model that returns a number. It is a governed decision system around price changes.

```text
Pricing request
  -> recommendation
  -> margin guardrail
  -> fairness guardrail
  -> large-change cap
  -> human review if needed
  -> audit
```

The recommender proposes a price. The control plane decides whether that price can be approved.

## Main Gates

1. **Idempotency gate**: duplicate keys return the original decision.
2. **Recommendation gate**: demand, inventory, and competitor signals produce a raw price.
3. **Margin gate**: price cannot fall below cost plus required margin.
4. **Fairness gate**: protected-segment increases route to human review.
5. **Large-change gate**: large price movement is capped and reviewed.
6. **Review gate**: sensitive decisions become reviewer packets.
7. **Audit gate**: terminal status and reason codes are recorded.

## File Roles

| File | Role |
| --- | --- |
| `service.py` | Main control flow |
| `recommender.py` | Raw pricing recommendation |
| `guardrails.py` | Business and fairness controls |
| `review.py` | Human-review packet |
| `audit.py` | Evidence record |
| `schemas.py` | Typed contracts |

## Walkthrough

Read the files in this order:

1. `schemas.py`: see what data enters and leaves the system.
2. `recommender.py`: inspect how the raw price is proposed.
3. `guardrails.py`: see why the recommendation may be denied, capped, reviewed, or approved.
4. `service.py`: follow the full request path and idempotency behavior.
5. `tests/test_dynamic_pricing_engine.py`: connect each branch to an executable case.

## Learning Exercises

1. Add a tenant-level maximum increase policy.
2. Add reason-code explanations for user-facing dashboards.
3. Add a price elasticity model that uses historical conversion.
4. Add reviewer approval and rejection outcomes.
5. Add an experiment holdout so not every product is auto-priced.
