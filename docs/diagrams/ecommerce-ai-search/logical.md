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
  Request[Search Request] --> Service[E-commerce Search Service]
  Service --> Policy[Search Policy]
  Policy --> Retrieval[Product Retrieval]
  Retrieval --> Filters[Category and Stock Filters]
  Filters --> Ranking[Preference and Value Ranking]
  Ranking --> Answer[Grounded Answer]
  Answer --> Audit[Audit]
  Audit --> Response[Search Response]
```
