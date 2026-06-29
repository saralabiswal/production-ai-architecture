# BP-30 AI-powered Anomaly Detection for Cloud Infrastructure

## Author

| Field | Value |
| --- | --- |
| Name | Sarala Biswal |
| Role | Author / Maintainer |
| LinkedIn | https://www.linkedin.com/in/saralabiswal |
| GitHub | https://github.com/saralabiswal |

## Metadata

| Field | Value |
| --- | --- |
| ID | BP-30 |
| Area | AI System Design |
| Difficulty | Medium |
| Source | `T07b_Technical_Architecture_Blueprints_All22.html` |
| Status | Draft |

## Executive Summary

Cloud infrastructure anomaly detection converts noisy telemetry into actionable findings and incidents. The system needs baselines, severity scoring, correlation, runbook recommendations, and audit evidence so operators can trust alerts.

Core principle:

> Do not page on every metric spike; correlate signals into actionable incidents.

## Core Requirements

- Accept metric batches with tenant, region, and idempotency key.
- Validate metric payloads.
- Compare known metrics against baselines.
- Ignore unknown metrics safely.
- Generate warning or critical findings.
- Correlate multiple findings by service.
- Create incidents for critical or correlated findings.
- Attach runbook recommendations.
- Audit terminal outcomes.
- Replay duplicate batches without duplicate audit writes.

## Logical Architecture

[Logical architecture diagram](../diagrams/cloud-anomaly-detection/logical.md)

```text
Metric batch
  -> Batch policy
  -> Baseline lookup
  -> Anomaly detection
  -> Correlation
  -> Incident and runbook
  -> Audit
  -> Anomaly response
```

## Runtime Flow

[Runtime sequence diagram](../diagrams/cloud-anomaly-detection/runtime-sequence.md)

1. Telemetry submits a metric batch.
2. Service checks idempotency key.
3. Policy validates tenant, region, and metric payload.
4. Detector loads baselines for known metrics.
5. Values outside tolerance become findings.
6. Correlator creates incidents for critical or related findings.
7. Audit records normal, anomaly, or incident status.

## Failure Handling

| Failure | Expected Behavior |
| --- | --- |
| Empty metric batch | Return `policy_denied` |
| Unknown metric | Ignore and continue |
| No findings | Return `normal` |
| Single warning finding | Return `anomaly_detected` |
| Critical finding | Return `incident_created` |
| Correlated findings | Return `incident_created` |
| Duplicate request | Return prior result without duplicate audit |

## Security and Governance

- Keep telemetry access scoped by tenant and region.
- Version baseline models and thresholds.
- Suppress maintenance windows and known deployment events.
- Require approval before risky remediation.
- Audit findings, incidents, and runbook recommendations.

## Reference Implementation Shape

The runnable reference lab lives in [examples/agent-workflow/labs/bp-30-cloud-anomaly-detection](../../examples/agent-workflow/labs/bp-30-cloud-anomaly-detection/).

```text
examples/agent-workflow/labs/bp-30-cloud-anomaly-detection/
  README.md
  IMPLEMENTATION_GUIDE.md
  PRODUCTION_HARDENING.md
  production_reference.py
  app/
    service.py
    schemas.py
    baselines.py
    detection.py
    correlation.py
    policy.py
    audit.py
  tests/
    test_cloud_anomaly_detection.py
```

## Related Material

- [Cloud Anomaly Detection Lab](../../examples/agent-workflow/labs/bp-30-cloud-anomaly-detection/)
- [Cloud Anomaly Detection Diagram Package](../diagrams/cloud-anomaly-detection/)
- [Agent Workflow Example](../../examples/agent-workflow/)
