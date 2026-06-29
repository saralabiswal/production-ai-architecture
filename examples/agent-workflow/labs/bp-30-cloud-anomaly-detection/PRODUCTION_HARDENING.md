# Production Hardening Notes

## Author

| Field | Value |
| --- | --- |
| Name | Sarala Biswal |
| Role | Author / Maintainer |
| LinkedIn | https://www.linkedin.com/in/saralabiswal |
| GitHub | https://github.com/saralabiswal |

This MVP demonstrates anomaly control flow. A production system needs streaming ingestion, adaptive baselines, topology-aware correlation, runbook automation, and incident operations.

Reference code sketch: [production_reference.py](production_reference.py)

## Detection

- Use rolling baselines, seasonality, and deployment context.
- Track metrics, logs, traces, events, and topology changes.
- Suppress known maintenance windows.
- Avoid single noisy signal paging unless severity is critical.

## Telemetry Providers

- Read metrics through provider-specific adapters, then normalize them before detection.
- Use AWS CloudWatch `get_metric_data()` for AWS estates and OCI Monitoring `summarize_metrics_data()` for OCI estates when those are the source systems.
- Keep provider namespaces, dimensions, and query language details out of the anomaly scoring code.
- Track provider throttling, missing datapoints, query latency, and stale telemetry separately from anomaly severity.

## Correlation

- Correlate by service, region, dependency graph, release, and customer impact.
- Group related findings into one incident.
- Attach likely cause and runbook candidates.

## Automation

- Require approval before risky remediation.
- Run safe diagnostics automatically.
- Capture remediation outcomes for future learning.

## Observability

- Track false positive rate, missed incident rate, time to detect, time to acknowledge, time to mitigate, and runbook success rate.
