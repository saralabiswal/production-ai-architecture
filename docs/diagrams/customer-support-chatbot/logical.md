# Customer Support Chatbot Logical Architecture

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
  Customer[Customer]

  subgraph Bot[Support Chatbot Boundary]
    API[Chat API]
    Policy[Request Policy]
    State[Conversation State]
    Intent[Intent Classifier]
    Knowledge[Knowledge Retrieval]
    Action[Action Planner]
    ActionPolicy[Action Policy]
  end

  subgraph Execution[Execution Path]
    Tools[Support Tools]
    Handoff[Human Handoff]
  end

  subgraph Governance[Governance]
    Audit[Audit Log]
    Eval[Evaluation Samples]
    Metrics[Metrics + Traces]
  end

  Response[Stable Response]

  Customer --> API --> Policy
  Policy -->|deny| Response
  Policy --> State --> Intent --> Knowledge --> Action --> ActionPolicy
  Policy -->|handoff| Handoff --> Response
  ActionPolicy -->|handoff| Handoff --> Response
  ActionPolicy -->|allow| Tools --> Response
  ActionPolicy -->|no action| Response
  Response --> Audit
  Response --> Eval
  Response --> Metrics
```

## Design Notes

- Request policy runs before intent classification.
- Knowledge retrieval happens before answer drafting.
- Tool actions are proposed before execution and checked by policy.
- Human handoff is a designed terminal state.
- Every terminal state returns the same response shape.
