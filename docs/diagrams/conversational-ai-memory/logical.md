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
  Request[Conversation Turn] --> Service[Conversational Memory Service]
  Service --> Idem[Idempotency Check]
  Idem --> Policy[Consent and Memory Policy]
  Policy --> Recall[Durable Memory Recall]
  Recall --> Responder[Memory-aware Response]
  Responder --> WritePolicy[Memory Write Decision]
  WritePolicy --> Stores[Session and Durable Stores]
  Stores --> Audit[Audit]
  Audit --> Response[Stable Memory Response]
```
