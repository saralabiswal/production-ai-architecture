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
  participant Test as test_graceful_degradation.py
  participant Req as DegradationRequest
  participant Service as GracefulDegradationService
  participant Model as DeterministicModelClient
  participant Cache as ResponseCache
  participant Review as ReviewQueue
  participant Template as TemplateResponder
  participant Audit as AuditLog
  Test->>Req: 01. DegradationRequest(...)
  Test->>Service: 02. handle(request)
  Service->>Service: 03. check idempotency cache
  Service->>Model: 04. generate(request)
  alt model unavailable
    Service->>Cache: 05. get(request)
    Service->>Review: 06. high_risk(request)
    opt high risk
      Service->>Review: 07. enqueue(request, reason)
    end
    opt low risk template
      Service->>Template: 08. compose(request)
    end
  end
  Service->>Audit: 09. write(...)
  Service-->>Test: 10. DegradationResponse
```
