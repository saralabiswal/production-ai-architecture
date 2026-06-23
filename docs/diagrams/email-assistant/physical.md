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
  Client[Mail Client Extension] --> API[Assistant API]
  API --> Service[Email Assistant Service]
  Service --> Mail[(Mailbox Provider)]
  Service --> Identity[Identity and Consent]
  Service --> Policy[Policy Engine]
  Service --> Model[Intent and Draft Model]
  Service --> Context[(Approved Context Store)]
  Service --> Calendar[Calendar Provider]
  Service --> Tasks[Task Provider]
  Service --> Approval[Approval Queue]
  Service --> Audit[(Audit Store)]
  Service --> Metrics[Metrics and Traces]
```
