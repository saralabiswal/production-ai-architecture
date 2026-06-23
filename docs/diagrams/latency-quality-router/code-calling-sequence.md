# Latency Quality Router Code Calling Sequence

## Author

| Field | Value |
| --- | --- |
| Name | Sarala Biswal |
| Role | Author / Maintainer |
| LinkedIn | https://www.linkedin.com/in/saralabiswal |
| GitHub | https://github.com/saralabiswal |

This view maps blueprint `7.16` to the concrete methods in `examples/ai-gateway/labs/07-16-latency-quality-router`.

```mermaid
sequenceDiagram
  autonumber
  participant UI as web/app.js
  participant H as LatencyQualityHandler
  participant Req as LatencyQualityRequest
  participant S as LatencyQualityService
  participant Auth as auth.py
  participant Policy as policy.py
  participant Profile as profiles.py
  participant Budget as budget.py
  participant Route as routing.py
  participant Cache as cache.py
  participant Retrieval as retrieval.py
  participant Provider as providers/mock.py
  participant Valid as validation.py
  participant Audit as audit.py

  UI->>H: 01. POST /v1/ai-routing/decide
  H->>Req: 02. from_dict(payload)
  Req-->>H: 03. LatencyQualityRequest
  H->>S: 04. handle(request, headers)
  S->>Auth: 05. resolve_identity(headers, request)
  Auth-->>S: 06. Identity or AuthError
  S->>Policy: 07. evaluate_pre_request(request, identity, config)
  Policy-->>S: 08. PolicyDecision
  S->>Profile: 09. select_profile(request)
  Profile-->>S: 10. RouteProfile
  S->>Budget: 11. allocate_execution_depth(request, profile)
  Budget-->>S: 12. ExecutionDepth
  S->>Route: 13. select_route(profile, override)
  Route-->>S: 14. ModelRoute
  S->>Cache: 15. get(cache_key)
  Cache-->>S: 16. CachedResponse or None
  S->>Retrieval: 17. retrieve(query, top_k)
  Retrieval-->>S: 18. RetrievedContext list
  S->>Provider: 19. generate(request, route, contexts)
  Provider-->>S: 20. ProviderResult or ProviderTimeout
  S->>Valid: 21. validate_output(result, decision, contexts)
  Valid-->>S: 22. QualityResult or ValidationError
  S->>S: 23. _response(...)
  S->>Audit: 24. _audit(...)
  S-->>H: 25. LatencyQualityResponse
  H->>H: 26. response.to_dict()
  H-->>UI: 27. JSON response
```

## Method Table

| Step | Method | Purpose | Output |
| --- | --- | --- | --- |
| 01 | `sendRequest()` | Browser workbench submits the scenario payload. | HTTP response JSON. |
| 02 | `LatencyQualityHandler.do_POST()` | HTTP boundary for route decisions. | Serialized response JSON. |
| 03 | `LatencyQualityRequest.from_dict()` | Normalizes raw JSON into dataclasses. | `LatencyQualityRequest`. |
| 04 | `LatencyQualityService.handle()` | Main orchestration method. | `LatencyQualityResponse`. |
| 05 | `resolve_identity()` | Validates bearer token, tenant, app, and scope. | `Identity` or `AuthError`. |
| 07 | `evaluate_pre_request()` | Applies tenant, data class, quality, and review policy. | `PolicyDecision`. |
| 09 | `TaskProfileResolver.select_profile()` | Maps task/risk/quality to a route profile. | `RouteProfile`. |
| 11 | `allocate_execution_depth()` | Adjusts retrieval, reranking, validation, or async behavior. | `ExecutionDepth`. |
| 13 | `RoutePlanner.select_route()` | Chooses provider/model route. | `ModelRoute`. |
| 15 | `ResponseCache.get()` | Looks up scoped cache entry. | `CachedResponse` or `None`. |
| 17 | `ContextStore.retrieve()` | Retrieves deterministic context for grounded routes. | Context list and latency. |
| 19 | `MockLatencyProvider.generate()` | Simulates provider output or timeout. | `ProviderResult`. |
| 21 | `validate_output()` | Applies citation and grounding checks. | `QualityResult`. |
| 24 | `AuditLog.write()` | Writes terminal decision evidence. | `AuditEvent`. |
