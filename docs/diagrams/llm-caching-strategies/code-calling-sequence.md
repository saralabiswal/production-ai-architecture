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
  participant Test as test_llm_caching_strategies.py
  participant Req as CacheRequest
  participant Service as LlmCachingService
  participant Policy as policy.py
  participant Norm as normalizer.py
  participant Cache as LlmResponseCache
  participant Provider as DeterministicLlmProvider
  participant Audit as AuditLog
  Test->>Req: 01. CacheRequest(...)
  Test->>Service: 02. handle(request)
  Service->>Service: 03. check idempotency cache
  Service->>Policy: 04. evaluate_request(request)
  Service->>Norm: 05. prompt_fingerprint(...)
  Service->>Norm: 06. semantic_terms(...)
  Service->>Policy: 07. should_bypass_cache(request)
  Service->>Cache: 08. get_exact(cache_key)
  opt semantic mode
    Service->>Cache: 09. get_semantic(...)
  end
  opt cache miss or bypass
    Service->>Provider: 10. generate(request)
  end
  opt eligible write
    Service->>Cache: 11. put(CacheEntry)
  end
  Service->>Audit: 12. write(...)
  Service-->>Test: 13. CacheResponse
```
