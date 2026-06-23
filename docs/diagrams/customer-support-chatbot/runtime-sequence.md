# Customer Support Chatbot Runtime Sequence

## Author

| Field | Value |
| --- | --- |
| Name | Sarala Biswal |
| Role | Author / Maintainer |
| LinkedIn | https://www.linkedin.com/in/saralabiswal |
| GitHub | https://github.com/saralabiswal |

This sequence follows one support message through the production control path.

```mermaid
sequenceDiagram
  autonumber
  participant Customer
  participant API as Chat API
  participant Policy as Policy
  participant State as Conversation Store
  participant Intent as Intent Classifier
  participant KB as Knowledge Base
  participant Tools as Support Tools
  participant Handoff as Human Queue
  participant Audit as Audit

  Customer->>API: Send message
  API->>Policy: Check sensitive data and escalation
  alt Denied
    API->>Audit: Record policy_denied
    API-->>Customer: policy_denied
  else Handoff requested
    API->>Handoff: Queue conversation
    API->>Audit: Record waiting_handoff
    API-->>Customer: waiting_handoff
  else Allowed
    API->>State: Load conversation
    API->>Intent: Classify intent
    API->>KB: Retrieve support articles
    API->>Policy: Check proposed action
    alt Action requires handoff
      API->>Handoff: Queue proposed action
      API-->>Customer: waiting_handoff
    else Action allowed
      API->>Tools: Execute approved tool
      Tools-->>API: Tool result
      API->>State: Save conversation turn
      API->>Audit: Record completed
      API-->>Customer: completed
    else No action
      API->>State: Save conversation turn
      API->>Audit: Record completed
      API-->>Customer: completed
    end
  end
```

## Design Notes

- Request policy can deny or hand off before classification.
- Action policy can hand off after intent and knowledge retrieval.
- Tool execution happens only after request and action policy pass.
