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
  Question[Question] --> Service[Conflict-aware RAG Service]
  Service --> Access[Access Gate]
  Access --> Retrieval[Evidence Retrieval]
  Retrieval --> Claims[Claim Extraction]
  Claims --> Conflict[Conflict Detection]
  Conflict --> Answer[Answer or Review Text]
  Answer --> Audit[Audit]
  Audit --> Response[RAG Response]
```
