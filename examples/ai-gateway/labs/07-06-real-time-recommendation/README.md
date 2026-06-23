# Real-time AI Recommendation Lab

## Author

| Field | Value |
| --- | --- |
| Name | Sarala Biswal |
| Role | Author / Maintainer |
| LinkedIn | https://www.linkedin.com/in/saralabiswal |
| GitHub | https://github.com/saralabiswal |

Status: MVP

This lab implements a small, dependency-light real-time AI recommendation system for blueprint `7.6`.

It is intentionally not just a ranking model. The service owns a low-latency serving workflow around request policy, online features, candidate retrieval, eligibility filters, ranking, fallback, audit, and idempotent replay.

## What It Demonstrates

- request policy before serving work
- online feature lookup
- candidate retrieval
- blocked-item filtering
- recent-item filtering
- age eligibility filtering
- deterministic ranking with explainable score components
- low-latency popular fallback
- no-eligible-candidate fallback
- audit events for served and fallback responses
- idempotent replay before duplicate audit writes

## Module Map

```text
app/
  service.py       recommendation orchestration and control gates
  schemas.py       request, item, feature, ranking, response, audit dataclasses
  features.py      in-memory online feature store
  candidates.py    in-memory candidate retrieval
  policy.py        request validation and eligibility filters
  ranking.py       deterministic ranker
  fallback.py      popular fallback recommendations
  audit.py         in-memory serving audit events
tests/
  test_real_time_recommendation.py
```

## Recommended Code Reading Path

1. `tests/test_real_time_recommendation.py`: see the expected serving scenarios.
2. `app/schemas.py`: understand request, item, user features, ranked result, and response objects.
3. `app/service.py`: read `RealTimeRecommendationService.recommend()` from top to bottom.
4. `app/features.py`: see online feature lookup.
5. `app/candidates.py`: see candidate retrieval.
6. `app/policy.py`: inspect request and eligibility filters.
7. `app/ranking.py`: see deterministic ranking.
8. `app/fallback.py`: see popular fallback behavior.
9. `app/audit.py`: see terminal serving audit events.

For implementation-level learning, use:

- [Implementation Guide](IMPLEMENTATION_GUIDE.md)
- [Code Calling Sequence](../../../../docs/diagrams/real-time-recommendation/code-calling-sequence.md)
- [HTML Diagram Viewer](../../../../docs/diagrams/real-time-recommendation/diagrams.html)

## Run Tests

From the repository root:

```bash
python3 -m unittest discover -s examples/ai-gateway/labs/07-06-real-time-recommendation/tests
```

Expected result:

```text
Ran 7 tests
OK
```

## Behavior Examples

Personalized ranking:

- user interests include `rag` and `search`
- recommendation `vid_rag` ranks first
- reason codes include `interest_match`

Eligibility filtering:

- blocked items are removed before ranking
- recently viewed items are removed before ranking
- age-restricted items are removed for underage users

Latency fallback:

- request latency budget is too small
- service skips personalized ranking
- popular fallback recommendations are returned

No eligible candidates:

- all retrieved candidates are filtered out
- service returns fallback recommendations

Invalid request:

- unsupported surface returns `policy_denied`

Idempotent replay:

- repeated idempotency key returns the stored response
- audit event count does not increase

## Related Blueprint and Pattern

- [7.6 Real-time AI Recommendation](../../../../docs/blueprints/07-06-real-time-recommendation.md)
- [Cost and Latency Management Pattern](../../../../docs/patterns/cost-and-latency-management.md)
- [Diagram Package](../../../../docs/diagrams/real-time-recommendation/)
- [AI Gateway Example](../../)

## Production Hardening

See [PRODUCTION_HARDENING.md](PRODUCTION_HARDENING.md).
