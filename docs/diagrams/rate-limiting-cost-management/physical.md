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
  App[Application] --> Gateway[AI Gateway]
  Gateway --> Plan[Tenant Plan Service]
  Gateway --> Limiter[(Distributed Rate Counter)]
  Gateway --> Pricing[Pricing and Token Service]
  Gateway --> Budget[(Budget Ledger)]
  Gateway --> Provider[LLM Provider]
  Gateway --> Audit[(Audit Store)]
  Gateway --> Metrics[Usage Metrics]
  Ops[Platform Ops] --> Plan
  Finance[Finance Dashboard] --> Budget
```
