# Code Calling Sequence

## Author

| Field | Value |
| --- | --- |
| Name | Sarala Biswal |
| Role | Author / Maintainer |
| LinkedIn | https://www.linkedin.com/in/saralabiswal |
| GitHub | https://github.com/saralabiswal |

```mermaid
sequenceDiagram
  autonumber
  participant Test as test_cloud_anomaly_detection.py
  participant Req as AnomalyRequest
  participant Service as CloudAnomalyDetectionService
  participant Policy as policy.py
  participant Detector as AnomalyDetector
  participant Baselines as BaselineRepository
  participant Correlator as IncidentCorrelator
  participant Audit as AuditLog
  Test->>Req: 01. AnomalyRequest(...)
  Test->>Service: 02. analyze(request)
  Service->>Service: 03. check idempotency cache
  Service->>Policy: 04. evaluate_request(request)
  Service->>Detector: 05. detect(metrics)
  Detector->>Baselines: 06. get(service, metric)
  Service->>Correlator: 07. correlate(findings)
  Service->>Audit: 08. write(...)
  Service-->>Test: 09. AnomalyResponse
```
