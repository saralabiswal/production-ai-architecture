# Enterprise Document Q&A Logical Architecture

## Author

| Field | Value |
| --- | --- |
| Name | Sarala Biswal |
| Role | Author / Maintainer |
| LinkedIn | https://www.linkedin.com/in/saralabiswal |
| GitHub | https://github.com/saralabiswal |

```mermaid
flowchart LR
  User[Enterprise User] --> API[Document Q&A API]
  API --> Idem[Idempotency Check]
  Idem --> Policy[Request Policy]
  Policy --> Retrieval[Retrieval]
  Retrieval --> Metadata[Metadata Filter]
  Metadata --> Access[Access Control List + Classification]
  Access --> Evidence[Allowed Evidence]
  Access --> Denied[Denied Evidence Count]
  Evidence --> Freshness[Freshness Check]
  Freshness --> Conflict[Conflict Check]
  Conflict --> Answer[Grounded Answer]
  Conflict --> Review[Needs Review]
  Evidence --> Citations[Citations]
  Answer --> Audit[Audit]
  Review --> Audit
  Audit --> Response[Stable Response]
```

## Read Notes

- The system answers only from allowed evidence.
- Denied evidence can be counted but not leaked.
- Freshness and conflicts are first-class gates, not prompt instructions.
