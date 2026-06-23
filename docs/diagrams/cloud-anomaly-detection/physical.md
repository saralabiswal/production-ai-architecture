# Physical View

## Author

| Field | Value |
| --- | --- |
| Name | Sarala Biswal |
| Role | Author / Maintainer |
| LinkedIn | https://www.linkedin.com/in/saralabiswal |
| GitHub | https://github.com/saralabiswal |

```mermaid
flowchart TB
  Cloud[Cloud Telemetry] --> Stream[Telemetry Stream]
  Stream --> Service[Anomaly Service]
  Service --> Baselines[(Baseline Store)]
  Service --> Topology[(Service Topology)]
  Service --> Incidents[Incident Manager]
  Service --> Runbooks[(Runbook Store)]
  Service --> Audit[(Audit Store)]
  Ops[On-call] --> Incidents
```
