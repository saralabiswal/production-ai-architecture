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
  Client[Application] --> LB[Global or Regional Load Balancer]
  LB --> A[Gateway zone-a]
  LB --> B[Gateway zone-b]
  LB --> C[Gateway zone-c]
  A --> Policy[(Policy Store)]
  B --> Policy
  C --> Policy
  A --> Audit[(Audit Stream)]
  B --> Audit
  C --> Audit
  A --> Metrics[Metrics Sink]
  B --> Metrics
  C --> Metrics
  Ops[Operations] --> LB
  Ops --> Metrics
```
