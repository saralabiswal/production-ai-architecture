# Rate Limiting and Cost Management Lab

## Author

| Field | Value |
| --- | --- |
| Name | Sarala Biswal |
| Role | Author / Maintainer |
| LinkedIn | https://www.linkedin.com/in/saralabiswal |
| GitHub | https://github.com/saralabiswal |

Status: MVP

This lab implements a small AI API control workflow for blueprint `BP-18`.

It demonstrates how a gateway can stop request bursts and reserve budget before an expensive model call is made.

## What It Demonstrates

- tenant plan lookup
- fixed-window request rate limiting
- model price validation
- token and cost estimation
- daily budget reservation
- near-budget warnings
- audit events
- idempotent replay before duplicate reservations or audit writes

## Module Map

```text
app/
  service.py       rate and cost orchestration
  schemas.py       request, plan, estimate, receipt, response, audit dataclasses
  plans.py         tenant plan repository
  rate_limit.py    fixed-window limiter and manual clock
  cost.py          deterministic token and cost estimation
  budget.py        budget ledger and reservations
  audit.py         terminal decision events
tests/
  test_rate_limiting_cost_management.py
```

## Run Tests

```bash
python3 -m unittest discover -s examples/ai-gateway/labs/bp-18-rate-limiting-cost-management/tests
```

Expected:

```text
Ran 9 tests
OK
```

## Related

- [Implementation Guide](IMPLEMENTATION_GUIDE.md)
- [Production Hardening](PRODUCTION_HARDENING.md)
- [Diagram Viewer](../../../../docs/diagrams/rate-limiting-cost-management/diagrams.html)
- [Blueprint BP-18](../../../../docs/blueprints/bp-18-rate-limiting-cost-management.md)
