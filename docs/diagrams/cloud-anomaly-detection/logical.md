# Logical View

## Author

| Field | Value |
| --- | --- |
| Name | Sarala Biswal |
| Role | Author / Maintainer |
| LinkedIn | https://www.linkedin.com/in/saralabiswal |
| GitHub | https://github.com/saralabiswal |

```mermaid
flowchart LR
  Metrics[Metric Batch] --> Service[Anomaly Detection Service]
  Service --> Policy[Batch Policy]
  Policy --> Baselines[Baseline Lookup]
  Baselines --> Detection[Anomaly Detection]
  Detection --> Correlation[Correlation]
  Correlation --> Incident[Incident and Runbook]
  Incident --> Audit[Audit]
  Audit --> Response[Anomaly Response]
```
