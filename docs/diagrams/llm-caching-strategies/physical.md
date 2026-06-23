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
  Client[Application] --> Gateway[AI Gateway]
  Gateway --> Policy[Cache Policy Engine]
  Gateway --> Exact[(Exact Cache Store)]
  Gateway --> Semantic[(Semantic Cache Index)]
  Gateway --> Provider[LLM Provider]
  Gateway --> Audit[(Audit Store)]
  Gateway --> Metrics[Cache Metrics]
  Admin[Policy Admin] --> Policy
  Admin --> Invalidation[Invalidation Job]
  Invalidation --> Exact
  Invalidation --> Semantic
```
