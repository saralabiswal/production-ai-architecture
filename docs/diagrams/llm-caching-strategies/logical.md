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
  Request[Gateway Request] --> Service[LLM Caching Service]
  Service --> Idem[Idempotency Check]
  Idem --> Policy[Cache Policy]
  Policy --> Exact[Exact Cache Lookup]
  Exact --> Semantic[Semantic Cache Lookup]
  Semantic --> Provider[LLM Provider on Miss]
  Provider --> Write[Eligible Cache Write]
  Write --> Audit[Audit]
  Audit --> Response[Stable Cache Response]
```
