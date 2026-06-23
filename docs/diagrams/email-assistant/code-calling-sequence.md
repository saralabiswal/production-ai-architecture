# Code Calling Sequence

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
  participant Test as test_email_assistant.py
  participant Msg as EmailMessage
  participant Req as EmailRequest
  participant Service as EmailAssistantService
  participant Mailbox as MailboxStore
  participant Policy as policy.py
  participant Intent as EmailIntentClassifier
  participant Context as EmailContextStore
  participant Planner as EmailActionPlanner
  participant Tools as EmailToolExecutor
  participant Drafting as EmailDraftComposer
  participant Audit as AuditLog
  Test->>Msg: 01. EmailMessage(...)
  Test->>Service: 02. ingest(messages)
  Test->>Req: 03. EmailRequest(...)
  Test->>Service: 04. handle(request)
  Service->>Mailbox: 05. get(message_id)
  Service->>Policy: 06. evaluate_request(request, message)
  Service->>Intent: 07. classify(message)
  Service->>Context: 08. retrieve(message, intent)
  Service->>Planner: 09. plan(message, intent)
  Service->>Policy: 10. evaluate_action(...)
  opt action allowed
    Service->>Tools: 11. execute(action)
  end
  Service->>Drafting: 12. compose(...)
  Service->>Audit: 13. write(AuditEvent)
  Service-->>Test: 14. EmailAssistantResponse
```
