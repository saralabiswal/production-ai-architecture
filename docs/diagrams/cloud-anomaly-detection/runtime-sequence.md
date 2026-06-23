# Runtime Sequence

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
  participant T as Telemetry
  participant S as Anomaly Service
  participant B as Baselines
  participant D as Detector
  participant C as Correlator
  participant A as Audit
  T->>S: Submit metric batch
  S->>S: Check idempotency key
  S->>B: Load baselines
  S->>D: Detect anomalies
  alt No findings
    S->>A: Write normal audit
    S-->>T: normal
  else Findings
    S->>C: Correlate findings
    S->>A: Write anomaly/incident audit
    S-->>T: anomaly or incident
  end
```
