# Multi-agent Workflow System Runtime Sequence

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
  participant P as Policy
  participant L as Planner
  participant Q as Scheduler
  participant A as Agents
  participant R as Review
  participant U as Audit

  C->>S: Submit workflow request
  S->>S: Check idempotency key
  alt Duplicate request
    S-->>C: Return saved decision with replayed=true
  else New request
    S->>P: Evaluate request policy
    alt Denied
      S->>U: Write policy_denied audit
      S-->>C: policy_denied
    else Allowed
      S->>L: Build task graph
      S->>Q: Execute dependency-ready tasks
      Q->>A: Run role-specific agents
      A-->>Q: Agent results
      Q-->>S: Ordered results
      S->>P: Evaluate result consistency
      alt Conflict
        S->>R: Create review packet
        S->>U: Write needs_review audit
        S-->>C: needs_review
      else Completed
        S->>U: Write completed audit
        S-->>C: completed
      end
    end
  end
```

## Design Notes

- Request policy runs before planning.
- Scheduling honors task dependencies.
- Conflict review happens after all required outputs exist.
