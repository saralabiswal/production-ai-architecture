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
  participant S as Email Assistant
  participant M as Mailbox
  participant P as Policy
  participant I as Intent Classifier
  participant X as Context Store
  participant A as Action Planner
  participant T as Tools
  participant L as Audit
  C->>S: Assist with message_id
  S->>S: Check idempotency key
  S->>M: Load message
  S->>P: Evaluate request policy
  alt Request denied or review
    S->>L: Write terminal audit
    S-->>C: policy_denied or waiting_review
  else Allowed
    S->>I: Classify email intent
    S->>X: Retrieve approved context
    S->>A: Propose bounded action
    S->>P: Evaluate action policy
    alt Action needs review
      S->>L: Write waiting_review audit
      S-->>C: waiting_review
    else Action allowed
      opt Tool proposed
        S->>T: Execute approved safe tool
      end
      S->>S: Compose draft
      S->>L: Write completed audit
      S-->>C: Draft and tool result
    end
  end
```
