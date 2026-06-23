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
  participant Test as test_failover_fallback.py
  participant Req as FailoverRequest
  participant Service as FailoverFallbackService
  participant Routes as RouteTable
  participant Health as ProviderHealth
  participant Provider as DeterministicProvider
  participant Audit as AuditLog
  Test->>Req: 01. FailoverRequest(...)
  Test->>Service: 02. handle(request)
  Service->>Service: 03. check idempotency cache
  Service->>Routes: 04. get(route_id)
  Service->>Health: 05. can_call(provider_id)
  Service->>Provider: 06. generate(request, route)
  opt primary failed and degraded allowed
    Service->>Routes: 07. fallback_for(route)
    Service->>Health: 08. can_call(fallback_provider)
    Service->>Provider: 09. generate(request, fallback)
  end
  Service->>Audit: 10. write(...)
  Service-->>Test: 11. FailoverResponse
```
