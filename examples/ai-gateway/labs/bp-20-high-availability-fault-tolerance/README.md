# High Availability and Fault Tolerance Lab

## Author

| Field | Value |
| --- | --- |
| Name | Sarala Biswal |
| Role | Author / Maintainer |
| LinkedIn | https://www.linkedin.com/in/saralabiswal |
| GitHub | https://github.com/saralabiswal |

Status: MVP

This lab implements a small high-availability control flow for blueprint `BP-20`.

It demonstrates how an AI gateway can serve through healthy instances, fail closed when critical dependencies are down, and degrade when noncritical dependencies are unavailable.

## What It Demonstrates

- zone-aware gateway instances
- critical versus noncritical dependency health
- fail-closed behavior for critical dependencies
- degraded serving for noncritical dependencies
- retry to another healthy instance
- unavailable response when no instance can serve
- audit events
- idempotent replay before duplicate audit writes

## Module Map

```text
app/
  service.py       availability orchestration
  schemas.py       request, topology, attempt, response, and audit dataclasses
  topology.py      instances and dependency health
  balancer.py      deterministic zone-aware instance choice
  worker.py        gateway instance execution and failure simulation
  audit.py         terminal availability events
tests/
  test_high_availability_fault_tolerance.py
```

## Run Tests

```bash
python3 -m unittest discover -s examples/ai-gateway/labs/bp-20-high-availability-fault-tolerance/tests
```

Expected:

```text
Ran 8 tests
OK
```

## Related

- [Implementation Guide](IMPLEMENTATION_GUIDE.md)
- [Production Hardening](PRODUCTION_HARDENING.md)
- [Diagram Viewer](../../../../docs/diagrams/high-availability-fault-tolerance/diagrams.html)
- [Blueprint BP-20](../../../../docs/blueprints/bp-20-high-availability-fault-tolerance.md)
