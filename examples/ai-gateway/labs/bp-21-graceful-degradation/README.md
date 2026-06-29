# Graceful Degradation Lab

## Author

| Field | Value |
| --- | --- |
| Name | Sarala Biswal |
| Role | Author / Maintainer |
| LinkedIn | https://www.linkedin.com/in/saralabiswal |
| GitHub | https://github.com/saralabiswal |

Status: MVP

This lab implements a small graceful degradation workflow for blueprint `BP-21`.

It demonstrates how a system can respond when the model is unavailable without pretending the full model path succeeded.

## What It Demonstrates

- model-first execution
- last-known-good cached response fallback
- template fallback
- human-review fallback for high-risk requests
- strict freshness that disables weak fallbacks
- unavailable response when no fallback is allowed
- audit events
- idempotent replay before duplicate review tickets or audit writes

## Module Map

```text
app/
  service.py       graceful degradation orchestration
  schemas.py       request, model result, review ticket, response, audit dataclasses
  model.py         deterministic model availability
  cache.py         last-known-good response cache
  template.py      safe template response
  review.py        high-risk review queue
  audit.py         terminal fallback events
tests/
  test_graceful_degradation.py
```

## Run Tests

```bash
python3 -m unittest discover -s examples/ai-gateway/labs/bp-21-graceful-degradation/tests
```

Expected:

```text
Ran 7 tests
OK
```

## Related

- [Implementation Guide](IMPLEMENTATION_GUIDE.md)
- [Production Hardening](PRODUCTION_HARDENING.md)
- [Diagram Viewer](../../../../docs/diagrams/graceful-degradation/diagrams.html)
- [Blueprint BP-21](../../../../docs/blueprints/bp-21-graceful-degradation.md)
