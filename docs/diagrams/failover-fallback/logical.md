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
  Request[Model Request] --> Service[Failover Service]
  Service --> Route[Primary Route]
  Route --> Health[Provider Health]
  Health --> Primary[Primary Provider Call]
  Primary --> FallbackPolicy[Degradation Policy]
  FallbackPolicy --> Fallback[Fallback Route]
  Fallback --> Audit[Audit]
  Audit --> Response[Completed or Degraded Response]
```
