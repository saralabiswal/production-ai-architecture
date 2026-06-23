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
  participant Test as test_conversational_ai_memory.py
  participant Req as MemoryRequest
  participant Service as ConversationalMemoryService
  participant Policy as policy.py
  participant Conv as ConversationStore
  participant Mem as DurableMemoryStore
  participant Resp as MemoryAwareResponder
  participant Audit as AuditLog
  Test->>Req: 01. MemoryRequest(...)
  Test->>Service: 02. handle(request)
  Service->>Service: 03. check idempotency cache
  Service->>Policy: 04. evaluate_request(request)
  Service->>Conv: 05. recent(session_id)
  Service->>Mem: 06. recall(user_id, message)
  Service->>Resp: 07. respond(request, recent, recalled)
  Service->>Policy: 08. decide_memory_write(request)
  opt approved durable memory
    Service->>Mem: 09. add(user_id, text, category, request_id)
  end
  Service->>Conv: 10. append(user turn)
  Service->>Conv: 11. append(assistant turn)
  Service->>Audit: 12. write(...)
  Service-->>Test: 13. MemoryResponse
```
