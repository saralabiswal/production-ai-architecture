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
  User[User] --> API[RAG API]
  API --> Auth[Access Policy]
  API --> Search[(Search Index)]
  API --> Claims[Claim Extractor]
  API --> Policy[Conflict Policy]
  API --> Review[Review Queue]
  API --> Audit[(Audit Store)]
  Sources[Source Systems] --> Search
  Reviewers[Reviewers] --> Review
```
