# Multi-region AI Deployment Lab

## Author

| Field | Value |
| --- | --- |
| Name | Sarala Biswal |
| Role | Author / Maintainer |
| LinkedIn | https://www.linkedin.com/in/saralabiswal |
| GitHub | https://github.com/saralabiswal |

Status: MVP

This lab implements a small multi-region AI routing workflow for blueprint `BP-22`.

It demonstrates how an AI gateway chooses a serving region using data residency, health, latency, replication lag, and failover policy.

## What It Demonstrates

- region topology
- data residency filtering
- cross-region failover policy
- health-aware routing
- latency-aware region selection
- replication-lag blocking
- audit events
- idempotent replay before duplicate provider calls or audit writes

## Module Map

```text
app/
  service.py       multi-region routing orchestration
  schemas.py       request, region, decision, response, audit dataclasses
  topology.py      region health, latency, and replication lag
  residency.py     residency policy
  router.py        region candidate filtering and selection
  provider.py      regional provider simulation
  audit.py         terminal region routing events
tests/
  test_multi_region_ai_deployment.py
```

## Run Tests

```bash
python3 -m unittest discover -s examples/ai-gateway/labs/bp-22-multi-region-ai-deployment/tests
```

Expected:

```text
Ran 7 tests
OK
```

## Related

- [Implementation Guide](IMPLEMENTATION_GUIDE.md)
- [Production Hardening](PRODUCTION_HARDENING.md)
- [Diagram Viewer](../../../../docs/diagrams/multi-region-ai-deployment/diagrams.html)
- [Blueprint BP-22](../../../../docs/blueprints/bp-22-multi-region-ai-deployment.md)
