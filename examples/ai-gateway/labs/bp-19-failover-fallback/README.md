# Failover and Fallback Lab

## Author

| Field | Value |
| --- | --- |
| Name | Sarala Biswal |
| Role | Author / Maintainer |
| LinkedIn | https://www.linkedin.com/in/saralabiswal |
| GitHub | https://github.com/saralabiswal |

Status: MVP

This lab implements a small AI provider failover workflow for blueprint `BP-19`.

It demonstrates how a gateway can try a primary provider, skip unhealthy providers, degrade to a fallback route, and record the routing decision.

## What It Demonstrates

- primary and fallback route configuration
- provider health checks
- circuit-breaker skip behavior
- deterministic provider failure
- degraded fallback response
- failure when degraded output is not allowed
- terminal audit events
- idempotent replay before duplicate provider calls or audit writes

## Module Map

```text
app/
  service.py       failover and fallback orchestration
  schemas.py       request, route, attempt, response, and audit dataclasses
  config.py        route table and fallback lookup
  health.py        provider health and circuit-breaker state
  provider.py      deterministic provider adapters
  audit.py         terminal routing events
tests/
  test_failover_fallback.py
```

## Run Tests

```bash
python3 -m unittest discover -s examples/ai-gateway/labs/bp-19-failover-fallback/tests
```

Expected:

```text
Ran 9 tests
OK
```

## Related

- [Implementation Guide](IMPLEMENTATION_GUIDE.md)
- [Production Hardening](PRODUCTION_HARDENING.md)
- [Diagram Viewer](../../../../docs/diagrams/failover-fallback/diagrams.html)
- [Blueprint BP-19](../../../../docs/blueprints/bp-19-failover-fallback.md)
