# AI Coding Agent Runtime Sequence

## Author

| Field | Value |
| --- | --- |
| Name | Sarala Biswal |
| Role | Author / Maintainer |
| LinkedIn | https://www.linkedin.com/in/saralabiswal |
| GitHub | https://github.com/saralabiswal |

This sequence follows one request through the production control path.

```mermaid
sequenceDiagram
  autonumber
  participant User as Engineer
  participant API as Coding Agent API
  participant Policy as Policy Engine
  participant Context as Context Loader
  participant Planner as Patch Planner
  participant Sandbox as Workspace Sandbox
  participant Tests as Test Runner
  participant Review as Review Service
  participant Audit as Audit Log

  User->>API: Submit goal, target files, idempotency key
  API->>Policy: Check request and file scope
  alt Request denied
    Policy-->>API: Deny with reason codes
    API->>Audit: Record policy_denied
    API-->>User: policy_denied
  else Request allowed
    API->>Context: Load approved file context
    Context-->>API: File snapshots
    API->>Planner: Generate patch plan
    Planner-->>API: Proposed changes and tests
    API->>Policy: Check generated plan
    alt Review required
      API->>Review: Queue plan and patch summary
      API->>Audit: Record waiting_review
      API-->>User: waiting_review
    else Proposal only
      API->>Audit: Record patch_proposed
      API-->>User: patch_proposed
    else Auto apply
      API->>Sandbox: Stage patch
      Sandbox->>Tests: Run deterministic checks
      alt Checks fail
        Tests-->>API: Failure details
        API->>Audit: Record tests_failed
        API-->>User: tests_failed
      else Checks pass
        Tests-->>API: Passed
        API->>Sandbox: Commit staged changes or publish patch
        API->>Audit: Record completed
        API-->>User: completed
      end
    end
  end
```

## Design Notes

- The provider/model planner is not the source of permission.
- Failed tests are a terminal state that prevents commit.
- Review and proposal-only modes are valid outputs, not partial failures.
