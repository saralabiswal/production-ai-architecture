# Production Hardening Notes

## Author

| Field | Value |
| --- | --- |
| Name | Sarala Biswal |
| Role | Author / Maintainer |
| LinkedIn | https://www.linkedin.com/in/saralabiswal |
| GitHub | https://github.com/saralabiswal |

This MVP demonstrates deterministic evaluation checks and release gates. A production evaluation system needs deeper datasets, metrics, review workflows, and CI integration.

Reference code sketch: [production_reference.py](production_reference.py)

## Golden Datasets

- Version every evaluation case and expected output requirement.
- Include representative happy paths, edge cases, adversarial cases, and policy-sensitive examples.
- Track who approved each case and when it was last reviewed.
- Split datasets into development, regression, and release gates.

## Metrics

- Track task success, groundedness, citation accuracy, safety, refusal quality, cost, and latency.
- Separate deterministic checks from LLM-judge checks.
- Calibrate judges against human labels before trusting them as release gates.
- Report confidence intervals for small or noisy datasets.

## Release Gates

- Run evaluations in CI before prompt, model, route, retriever, or policy changes.
- Compare candidate runs against a baseline, not only against absolute thresholds.
- Require manual approval when high-impact workflows regress.
- Store immutable reports for audit.

## Data Handling

- Redact sensitive prompt and output data in reports.
- Keep evaluation data classification separate from production telemetry.
- Define retention and deletion rules for sampled production traces.

## Operations

- Trend scores over time to detect drift.
- Alert when online telemetry deviates from offline evaluation assumptions.
- Add replay pipelines for sampled production failures.
