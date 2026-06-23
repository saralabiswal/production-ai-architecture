# Runtime Sequence

## Author

| Field | Value |
| --- | --- |
| Name | Sarala Biswal |
| Role | Author / Maintainer |
| LinkedIn | https://www.linkedin.com/in/saralabiswal |
| GitHub | https://github.com/saralabiswal |

```mermaid
sequenceDiagram
  autonumber
  participant C as Client
  participant S as Memory Service
  participant P as Policy
  participant M as Durable Memory
  participant R as Responder
  participant E as Session Store
  participant A as Audit
  C->>S: Submit conversation turn
  S->>S: Check idempotency key
  alt Delete requested
    S->>M: Delete user memories
    S->>A: Write memory_deleted audit
    S-->>C: memory_deleted
  else Normal turn
    S->>P: Validate consent
    alt Denied
      S->>A: Write policy_denied audit
      S-->>C: policy_denied
    else Allowed
      S->>E: Read recent session turns
      S->>M: Recall relevant user memories
      S->>R: Compose answer
      S->>P: Decide memory write
      opt Approved memory
        S->>M: Store durable memory
      end
      S->>E: Append user and assistant turns
      S->>A: Write completed audit
      S-->>C: Memory response
    end
  end
```
