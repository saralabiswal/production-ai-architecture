# Cloud Anomaly Detection Implementation Guide

## Author

| Field | Value |
| --- | --- |
| Name | Sarala Biswal |
| Role | Author / Maintainer |
| LinkedIn | https://www.linkedin.com/in/saralabiswal |
| GitHub | https://github.com/saralabiswal |

Use this guide with [CloudAnomalyDetectionService.analyze()](app/service.py) and [test_cloud_anomaly_detection.py](tests/test_cloud_anomaly_detection.py).

## Mental Model

Cloud anomaly detection is a signal pipeline.

```text
Metric batch
  -> request policy
  -> baseline lookup
  -> anomaly scoring
  -> correlation
  -> incident or anomaly result
  -> audit
```

The system should avoid alerting on every single noisy metric, but create incidents when a finding is critical or multiple signals correlate.

## Main Gates

1. **Idempotency gate**: duplicate keys return the same incident decision.
2. **Policy gate**: empty or invalid batches are denied.
3. **Baseline gate**: unknown metrics are ignored.
4. **Detection gate**: values outside tolerance become findings.
5. **Severity gate**: large deviations become critical.
6. **Correlation gate**: multiple findings for one service create incidents.
7. **Audit gate**: terminal outcome is recorded.

## File Roles

| File | Role |
| --- | --- |
| `service.py` | Main control flow |
| `baselines.py` | Expected metric ranges |
| `detection.py` | Finding generation |
| `correlation.py` | Incident creation |
| `policy.py` | Batch validation |
| `audit.py` | Decision evidence |
| `providers/aws_cloudwatch.py` | Optional AWS CloudWatch metric reader |
| `providers/oci_monitoring.py` | Optional OCI Monitoring metric reader |
| `tests/test_cloud_metric_providers.py` | Fake-client tests for cloud metric adapters |

## Cloud Provider Adapter Path

The core lab accepts already-normalized `MetricPoint` objects. In production,
those points usually come from telemetry APIs.

Read the adapters after you understand `service.py`:

1. `AwsCloudWatchMetricReader.read_latest()` builds `MetricDataQueries`, calls CloudWatch `get_metric_data()`, and keeps the latest value per query.
2. `OciMonitoringMetricReader.read_latest()` builds OCI Monitoring query details, calls `summarize_metrics_data()`, and keeps the latest aggregated datapoint.
3. `tests/test_cloud_metric_providers.py` injects fake clients so the request contract is testable without cloud credentials.

## Learning Exercises

1. Add rolling baselines.
2. Add seasonality-aware thresholds.
3. Add service topology correlation.
4. Add automatic remediation with approval gates.
5. Add alert suppression windows after incident creation.
6. Wire a cloud metric reader behind configuration while keeping the anomaly service provider-neutral.
