# Code Generation and Review Runtime Sequence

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
  participant U as User
  participant S as Review Service
  participant I as Idempotency Store
  participant P as Policy
  participant R as Repository
  participant G as Generator
  participant V as Static Reviewer
  participant T as Test Runner
  participant A as Audit
  U->>S: Submit code-generation request
  S->>I: Check idempotency key
  alt Existing result
    I-->>S: Stored result
    S-->>U: Replayed result
  else New request
    S->>P: Evaluate request policy
    alt Request denied
      S->>A: Write policy_denied
      S-->>U: policy_denied
    else Request allowed
      S->>R: Load target file snapshots
      S->>G: Generate inspectable changes
      S->>V: Review generated changes
      S->>P: Evaluate findings
      alt Blocker
        S->>A: Write policy_denied
        S-->>U: policy_denied
      else Human review required
        S->>A: Write needs_review
        S-->>U: needs_review
      else Clean and auto merge
        S->>T: Run tests
        alt Tests fail
          S->>A: Write tests_failed
          S-->>U: tests_failed
        else Tests pass
          S->>R: Merge changes
          S->>A: Write merged
          S-->>U: merged
        end
      end
    end
  end
```
