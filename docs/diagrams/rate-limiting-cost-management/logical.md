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
  Request[AI API Request] --> Service[Rate and Cost Service]
  Service --> Idem[Idempotency Check]
  Idem --> Plan[Tenant Plan]
  Plan --> Rate[Rate Limit Gate]
  Rate --> Estimate[Cost Estimate]
  Estimate --> Budget[Budget Reservation]
  Budget --> Audit[Audit]
  Audit --> Response[Usage Decision]
```
