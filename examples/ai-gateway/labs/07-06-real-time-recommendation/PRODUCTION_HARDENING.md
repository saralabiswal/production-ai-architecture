# Production Hardening Notes

## Author

| Field | Value |
| --- | --- |
| Name | Sarala Biswal |
| Role | Author / Maintainer |
| LinkedIn | https://www.linkedin.com/in/saralabiswal |
| GitHub | https://github.com/saralabiswal |

This MVP demonstrates the control flow for real-time AI recommendation. A production system needs stronger controls around online features, candidate generation, ranking models, policy filters, experimentation, latency, audit, and feedback loops.

Reference code sketch: [production_reference.py](production_reference.py)

## Online Features

- Precompute user, item, session, and context features for low-latency reads.
- Track feature freshness and fallback when online features are stale or missing.
- Keep training and serving feature definitions aligned.
- Enforce tenant and privacy boundaries in the feature store.

## Candidate Retrieval

- Use multiple candidate sources such as collaborative filtering, content similarity, trending, editorial, and sponsored items.
- Limit candidate set size before ranking.
- Apply hard eligibility filters before ranker scoring.
- Track candidate source contribution for debugging.

## Ranking

- Version ranker models and feature sets.
- Keep ranker timeout lower than the page-render deadline.
- Add diversity, freshness, and business-rule constraints after model scoring.
- Support fallback when the ranker times out or returns invalid output.

## Policy and Safety

- Filter blocked, expired, age-restricted, region-restricted, and already-consumed items before ranking.
- Keep policy rules outside the model.
- Support tenant, surface, locale, age, and compliance rules.
- Audit why items were filtered when possible.

## Experimentation

- Assign experiment buckets deterministically.
- Log model version, feature version, candidate source, and experiment bucket.
- Measure click-through, conversion, long-term retention, safety, and complaint rates.
- Guard against optimizing only short-term clicks.

## Latency and Availability

- Define budgets for feature lookup, retrieval, ranking, post-processing, and audit.
- Use popular, editorial, or cached fallback recommendations when personalized serving cannot finish.
- Monitor p50, p95, p99 latency by surface.
- Protect the product page from recommendation-service failures.

## Audit and Feedback

- Log request context, recommended item IDs, reason codes, model version, feature version, and trace ID.
- Capture impressions, clicks, hides, reports, purchases, and dwell time.
- Feed moderated or blocked items back into policy and training data pipelines.
- Avoid logging sensitive user features unnecessarily.
