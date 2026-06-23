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
  Client[Search User Interface] --> Service[Multi-modal Search Service]
  Service --> Idem[Idempotency Check]
  Idem --> Policy[Request Policy]
  Policy --> Narrow[Modality and Metadata Narrowing]
  Narrow --> Score[Multi-signal Scoring]
  Score --> Access[Access Control and Classification]
  Access --> Rank[Rank Fusion]
  Rank --> Audit[Audit]
  Audit --> Response[Stable Search Response]
```
