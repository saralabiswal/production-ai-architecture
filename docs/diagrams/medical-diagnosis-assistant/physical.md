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
  App[Patient or Care Team App] --> API[Clinical Assistant API]
  API --> Service[Medical Assistant Service]
  Service --> Consent[Consent Service]
  Service --> Policy[Clinical Policy Engine]
  Service --> Guidance[(Approved Guidance Store)]
  Service --> Model[Signal Extraction Model]
  Service --> Review[Clinician Review Queue]
  Service --> Audit[(Clinical Audit Store)]
  Service --> Metrics[Safety Metrics and Traces]
  Review --> Clinician[Clinician Workflow]
```
