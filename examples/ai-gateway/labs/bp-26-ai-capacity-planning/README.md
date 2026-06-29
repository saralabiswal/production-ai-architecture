# AI Capacity Planning Lab

## Author

| Field | Value |
| --- | --- |
| Name | Sarala Biswal |
| Role | Author / Maintainer |
| LinkedIn | https://www.linkedin.com/in/saralabiswal |
| GitHub | https://github.com/saralabiswal |

Status: MVP

This lab implements a small AI capacity planning workflow for blueprint `BP-26`.

It converts workload forecasts into token-per-minute demand, concurrency demand, gateway replica needs, provider quota checks, and scaling recommendations.

## What It Demonstrates

- workload forecast modeling
- peak multiplier and headroom
- token-per-minute calculation
- concurrency calculation from latency target
- provider quota validation
- gateway replica sizing
- capacity gap recommendations
- audit events
- idempotent replay before duplicate audit writes

## Module Map

```text
app/
  service.py       capacity planning orchestration
  schemas.py       forecast, pool, plan, response, audit dataclasses
  pools.py         current provider quota and gateway capacity
  calculator.py    token, concurrency, replica, and action math
  audit.py         terminal planning events
tests/
  test_ai_capacity_planning.py
```

## Run Tests

```bash
python3 -m unittest discover -s examples/ai-gateway/labs/bp-26-ai-capacity-planning/tests
```

Expected:

```text
Ran 7 tests
OK
```

## Related

- [Implementation Guide](IMPLEMENTATION_GUIDE.md)
- [Production Hardening](PRODUCTION_HARDENING.md)
- [Diagram Viewer](../../../../docs/diagrams/ai-capacity-planning/diagrams.html)
- [Blueprint BP-26](../../../../docs/blueprints/bp-26-ai-capacity-planning.md)
