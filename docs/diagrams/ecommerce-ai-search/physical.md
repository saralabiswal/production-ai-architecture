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
  Shopper[Shopper App] --> API[Search API]
  API --> Policy[Search Policy]
  API --> Search[(Product Search Index)]
  API --> Inventory[(Inventory Service)]
  API --> Pricing[(Pricing Service)]
  API --> Ranker[Ranking Service]
  API --> Generator[Grounded Answer Generator]
  API --> Audit[(Audit Store)]
  Merch[Merchandising Admin] --> Ranker
```
