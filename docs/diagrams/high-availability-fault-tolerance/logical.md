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
  Request[Gateway Request] --> Service[High Availability Service]
  Service --> Idem[Idempotency Check]
  Idem --> Critical[Critical Dependency Gate]
  Critical --> Noncritical[Noncritical Dependency Gate]
  Noncritical --> Balancer[Healthy Instance Selection]
  Balancer --> Worker[Gateway Instance]
  Worker --> Retry[Retry Another Instance]
  Retry --> Audit[Audit]
  Audit --> Response[Completed Degraded or Unavailable]
```
