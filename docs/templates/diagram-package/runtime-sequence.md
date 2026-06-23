# Scenario Runtime Sequence

## Author

| Field | Value |
| --- | --- |
| Name | Sarala Biswal |
| Role | Author / Maintainer |
| LinkedIn | https://www.linkedin.com/in/saralabiswal |
| GitHub | https://github.com/saralabiswal |

This view shows one request moving through the system.

```mermaid
sequenceDiagram
  autonumber
  participant C as Client
  participant S as Service
  participant P as Policy
  participant E as Executor
  participant A as Audit

  C->>S: Submit request
  S->>P: Evaluate policy
  Note over S,P: Gate 1: deterministic control before execution

  alt Denied
    P-->>S: reason codes
    S->>A: Write decision
    S-->>C: denied
  else Allowed
    P-->>S: allowed
    S->>E: Execute workflow
    E-->>S: result
    S->>A: Write completed event
    S-->>C: completed
  end
```

## Design Notes

- Use `autonumber`.
- Show early exits clearly.
- Keep exception branches compact.

