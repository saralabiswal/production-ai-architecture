# Cloud Anomaly Detection Lab

## Author

| Field | Value |
| --- | --- |
| Name | Sarala Biswal |
| Role | Author / Maintainer |
| LinkedIn | https://www.linkedin.com/in/saralabiswal |
| GitHub | https://github.com/saralabiswal |

Status: MVP

This lab implements a small cloud infrastructure anomaly detection workflow for blueprint `BP-30`.

It demonstrates metric baseline comparison, anomaly severity, correlated incident creation, runbook recommendation, audit, and idempotency.

## What It Demonstrates

- metric batch policy
- baseline lookup
- tolerance-based anomaly detection
- warning versus critical severity
- correlated incident creation
- runbook recommendation
- unknown metric handling
- audit events
- idempotent replay before duplicate audit writes
- optional AWS CloudWatch and OCI Monitoring metric reader adapters

## Module Map

```text
app/
  service.py       anomaly detection orchestration
  schemas.py       metric, request, baseline, finding, incident, response dataclasses
  baselines.py     expected metric behavior
  detection.py     baseline comparison and severity
  correlation.py   incident creation from correlated findings
  policy.py        metric batch validation
  audit.py         terminal anomaly events
  providers/
    aws_cloudwatch.py   CloudWatch GetMetricData request shape
    oci_monitoring.py   OCI Monitoring summarizeMetricsData request shape
tests/
  test_cloud_anomaly_detection.py
  test_cloud_metric_providers.py
```

## Recommended Code Reading Path

1. `tests/test_cloud_anomaly_detection.py`: start with the expected anomaly scenarios.
2. `app/schemas.py`: understand metric points, findings, incidents, and responses.
3. `app/service.py`: read `CloudAnomalyDetectionService.analyze()` from top to bottom.
4. `app/baselines.py`, `app/detection.py`, and `app/correlation.py`: follow baseline comparison through incident creation.
5. `app/providers/aws_cloudwatch.py` and `app/providers/oci_monitoring.py`: see how real cloud telemetry can be read and normalized.
6. `tests/test_cloud_metric_providers.py`: verify those cloud request shapes without credentials.

## Run Tests

```bash
python3 -m unittest discover -s examples/agent-workflow/labs/bp-30-cloud-anomaly-detection/tests
```

Expected:

```text
Ran 9 tests
OK
```

## Cloud Provider References

- AWS path calls CloudWatch `get_metric_data()` and converts the latest value per query into `MetricPoint`.
- OCI path calls Monitoring `summarize_metrics_data()` and converts latest aggregated datapoints into `MetricPoint`.
- The lab service stays provider-neutral because it consumes normalized metric points.

## Related

- [Implementation Guide](IMPLEMENTATION_GUIDE.md)
- [Production Hardening](PRODUCTION_HARDENING.md)
- [Diagram Viewer](../../../../docs/diagrams/cloud-anomaly-detection/diagrams.html)
- [Blueprint BP-30](../../../../docs/blueprints/bp-30-cloud-anomaly-detection.md)
