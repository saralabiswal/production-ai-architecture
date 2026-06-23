# Agent Workflow Runtime Sequence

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
  participant S as Workflow Service
  participant I as Idempotency Store
  participant P as Policy
  participant L as Planner
  participant R as Review Queue
  participant T as Tool Executor
  participant K as Checkpoints

  C->>S: Submit workflow goal
  S->>I: Check idempotency key

  alt Existing result
    I-->>S: Stored result
    S-->>C: replayed result
  else New workflow
    S->>P: Evaluate request policy
    alt Blocked goal
      P-->>S: denied reason codes
      S->>K: Save stopped checkpoint
      S-->>C: policy_denied
    else Allowed goal
      S->>L: Generate bounded plan
      L-->>S: Plan steps
      S->>P: Evaluate generated plan
      alt Plan uses disallowed tool
        P-->>S: denied reason codes
        S->>K: Save stopped checkpoint
        S-->>C: policy_denied
      else Plan allowed
        alt Human review required
          S->>R: Queue plan for approval
          S->>K: Save waiting_review checkpoint
          S-->>C: waiting_review
        else Execute tools
          loop For each plan step
            S->>T: Execute approved tool step
            T-->>S: Tool result
            S->>K: Save tool checkpoint
          end
          S->>I: Save final result by idempotency key
          S-->>C: completed result
        end
      end
    end
  end
```
