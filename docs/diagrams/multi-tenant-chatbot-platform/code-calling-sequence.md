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
  participant Test as test_multi_tenant_chatbot_platform.py
  participant Req as ChatRequest
  participant Service as MultiTenantChatbotService
  participant Tenants as TenantRegistry
  participant Policy as policy.py
  participant Quota as MessageQuota
  participant Knowledge as TenantKnowledgeBase
  participant Responder as TenantResponder
  participant Audit as AuditLog
  Test->>Req: 01. ChatRequest(...)
  Test->>Service: 02. chat(request)
  Service->>Service: 03. check idempotency cache
  Service->>Tenants: 04. get(tenant_id)
  Service->>Policy: 05. evaluate_request(request, config)
  Service->>Quota: 06. reserve(tenant_id, quota)
  Service->>Knowledge: 07. search(request)
  Service->>Responder: 08. compose(request, config, articles)
  Service->>Audit: 09. write(...)
  Service-->>Test: 10. ChatbotResponse
```
