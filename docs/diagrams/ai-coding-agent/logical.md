# AI Coding Agent Logical Architecture

## Author

| Field | Value |
| --- | --- |
| Name | Sarala Biswal |
| Role | Author / Maintainer |
| LinkedIn | https://www.linkedin.com/in/saralabiswal |
| GitHub | https://github.com/saralabiswal |

This view shows responsibility flow. It intentionally avoids deployment details.

```mermaid
flowchart LR
  User[Engineer or Issue]

  subgraph Agent[AI Coding Agent Boundary]
    API[Coding Agent API]
    Policy[Request Policy]
    Context[Scoped Context Loader]
    Planner[Patch Planner]
    PlanPolicy[Plan Policy]
  end

  subgraph Workspace[Workspace Execution]
    Stage[Staged Workspace]
    Tests[Deterministic Checks]
    Commit[Commit or Patch Artifact]
  end

  subgraph Governance[Governance]
    Review[Human Review]
    Audit[Audit Log]
    Eval[Evaluation Samples]
  end

  Result[Stable Result]

  User --> API --> Policy
  Policy -->|deny| Result
  Policy --> Context --> Planner --> PlanPolicy
  PlanPolicy -->|deny| Result
  PlanPolicy -->|review| Review --> Result
  PlanPolicy -->|proposal only| Result
  PlanPolicy -->|auto apply| Stage --> Tests
  Tests -->|fail| Result
  Tests -->|pass| Commit --> Result
  Policy --> Audit
  PlanPolicy --> Audit
  Tests --> Audit
  Commit --> Audit
  Commit --> Eval
```

## Design Notes

- File scope is explicit before context loading.
- The planner proposes a patch; policy decides whether the patch can proceed.
- Review is a first-class terminal state, not an exception.
- Tests run against staged workspace content before commit.
- Every terminal state returns one stable response shape.
