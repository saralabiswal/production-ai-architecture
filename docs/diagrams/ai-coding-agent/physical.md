# AI Coding Agent Physical Architecture

## Author

| Field | Value |
| --- | --- |
| Name | Sarala Biswal |
| Role | Author / Maintainer |
| LinkedIn | https://www.linkedin.com/in/saralabiswal |
| GitHub | https://github.com/saralabiswal |

This view shows a production deployment shape. The lab keeps these boundaries in memory.

```mermaid
flowchart TB
  User[Engineer / Issue Tracker] --> Edge[API Gateway]
  Edge --> Agent[CodingAgentService]

  Agent --> Identity[Identity + Repository Authorization]
  Agent --> Policy[Policy Engine]
  Agent --> Context[Context Loader]
  Context --> Repo[Source Repository]

  Agent --> Planner[Model or Deterministic Planner]
  Planner --> ModelGateway[Model Gateway]

  Agent --> Sandbox[Ephemeral Workspace Sandbox]
  Sandbox --> TestRunner[Test Runner]
  TestRunner --> Artifacts[Test Logs + Patch Artifacts]

  Agent --> Review[Code Review / Pull Request Service]
  Review --> SourceControl[Source Control Provider]

  Agent --> Audit[Audit Store]
  Agent --> Metrics[Metrics + Traces]
  Agent --> Eval[Evaluation Dataset]
```

## Design Notes

- A production system should use an ephemeral sandbox instead of the developer's local working tree.
- Source-control writes should go through branch and pull-request workflows.
- Policy should run before context loading and again before patch staging.
- Test execution should run with controlled network, filesystem, and time budgets.
