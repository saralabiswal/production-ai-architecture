# Customer Support Chatbot Physical Architecture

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
  Web[Web / Mobile Chat] --> Edge[API Gateway]
  Edge --> Bot[CustomerSupportChatbotService]

  Bot --> Identity[Customer Identity]
  Bot --> Conversation[Conversation Store]
  Bot --> Policy[Policy Engine]
  Bot --> Intent[Intent Service]
  Bot --> KB[Knowledge Base]
  Bot --> Tools[Tool Executor]

  Tools --> Orders[Order Service]
  Tools --> Refunds[Refund Workflow]
  Tools --> Tickets[Ticketing System]

  Bot --> Handoff[Human Support Queue]
  Bot --> Audit[Audit Store]
  Bot --> Metrics[Metrics + Traces]
  Bot --> Eval[Conversation Evaluation]
```

## Design Notes

- Account-specific tools require authenticated identity.
- Knowledge should preserve article ID, version, freshness, and source URI.
- Tool execution should use idempotency keys.
- Handoff packets should include intent, policy, retrieved articles, proposed action, and trace ID.
