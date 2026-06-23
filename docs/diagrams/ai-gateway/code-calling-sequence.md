# AI Gateway Code Calling Sequence

## Author

| Field | Value |
| --- | --- |
| Name | Sarala Biswal |
| Role | Author / Maintainer |
| LinkedIn | https://www.linkedin.com/in/saralabiswal |
| GitHub | https://github.com/saralabiswal |

This view maps the AI Gateway learning workbench and MVP code to the runtime architecture. Use it to connect the conceptual gateway flow to the concrete methods in `examples/ai-gateway/`.

```mermaid
sequenceDiagram
  autonumber
  participant UI as web/app.js
  participant H as GatewayHandler
  participant Req as GatewayRequest
  participant S as GatewayService
  participant Auth as auth.py
  participant Policy as policy.py
  participant Route as routing.py
  participant Cache as cache.py
  participant Provider as providers/mock.py
  participant Audit as audit.py

  UI->>H: 01. POST /v1/gateway/chat
  H->>Req: 02. GatewayRequest.from_dict(payload)
  Req-->>H: 03. GatewayRequest
  H->>S: 04. handle(request, headers)

  S->>Auth: 05. resolve_identity(headers, request)
  Auth-->>S: 06. Identity or AuthError
  S->>Policy: 07. evaluate_pre_request(request, identity, config)
  Policy-->>S: 08. PolicyDecision

  alt Denied or review required
    S->>S: 09a. _response(status, decision)
    S->>Audit: 10a. _audit(request, action, decision, trace_id)
    S-->>H: 11a. GatewayResponse
  else Allowed
    S->>Route: 09b. select_route(request)
    Route-->>S: 10b. Route
    S->>S: 11b. check_budget(config, tenant, estimated_tokens)
    S->>Cache: 12b. get(cache_key)

    alt Cache hit
      Cache-->>S: 13c. CachedValue
      S->>S: 14c. _response(cached=true)
      S->>Audit: 15c. _audit(completed_cache_hit)
      S-->>H: 16c. GatewayResponse
    else Cache miss
      S->>Provider: 13d. generate(request, route)
      alt Primary provider fails
        Provider-->>S: 14d. ProviderError
        S->>Route: 15d. fallback_route(route)
        Route-->>S: 16d. fallback Route
        S->>Provider: 17d. generate(request, fallback)
      end
      Provider-->>S: 18d. ProviderResult
      S->>Policy: 19d. evaluate_post_response(text)
      Policy-->>S: 20d. PolicyDecision
      S->>S: 21d. consume_budget(config, tenant, usage)
      S->>S: 22d. _response(status, output, route, usage)
      S->>Cache: 23d. set(cache_key, CachedValue)
      S->>Audit: 24d. _audit(request, status, decision, trace_id)
      S-->>H: 25d. GatewayResponse
    end
  end

  H->>H: 26. response.to_dict()
  H-->>UI: 27. JSON response
  UI->>UI: 28. renderFlow + renderResponse + refreshAudit
```

## Method Table

| Step | Method | Purpose | Input | Output |
| --- | --- | --- | --- | --- |
| 01 | `sendGatewayRequest()` | Workbench browser function that submits a scenario or custom request. | Form state or scenario payload. | HTTP response JSON, then UI flow/response/audit refresh. |
| 02 | `GatewayHandler.do_POST()` | HTTP boundary for `POST /v1/gateway/chat`. | Headers and JSON request body. | Serialized `GatewayResponse` JSON. |
| 03 | `GatewayRequest.from_dict()` | Normalizes raw JSON into typed request dataclasses. | Dictionary containing tenant, user, request, input, and options. | `GatewayRequest`. |
| 04 | `GatewayService.handle()` | Main orchestrator for the gateway control path. | `GatewayRequest` and HTTP-style headers. | `GatewayResponse` with status, route, usage, cost, and decision flow. |
| 05 | `resolve_identity()` | Validates bearer token shape, tenant header, app header, and scopes. | Headers plus request tenant/user context. | `Identity` or `AuthError`. |
| 07 | `evaluate_pre_request()` | Applies scope, tenant, model allowlist, blocked term, PII, and review checks. | Request, identity, and gateway config. | `PolicyDecision`. |
| 09b | `RoutePlanner.select_route()` | Selects model route by requested model or quality tier. | `GatewayRequest`. | `Route` or `RoutingError`. |
| 11b | `check_budget()` | Stops requests that exceed tenant token budget before provider invocation. | Gateway config, tenant ID, estimated token count. | No value, or `BudgetExceeded`. |
| 12b | `ResponseCache.get()` | Looks for a tenant/app/route/model/policy-scoped cached response. | Cache key generated from request, identity, route, and policy version. | `CachedValue` or `None`. |
| 13d | `MockProvider.generate()` | Deterministic provider adapter used by the learning example. | Gateway request and selected route. | `ProviderResult` or `ProviderError`. |
| 19d | `evaluate_post_response()` | Validates provider output before final response. | Provider response text. | `PolicyDecision`. |
| 09a/14c/22d | `GatewayService._response()` | Builds the structured gateway response and decision-flow trace. | Status, output, policy decision, route, usage, trace ID. | `GatewayResponse`. |
| 10a/15c/24d | `GatewayService._audit()` | Writes an audit event with decision metadata, hashes, latency, and trace ID. | Request, action, policy decision, trace ID, output. | Appended `AuditEvent`. |
| 26 | `GatewayResponse.to_dict()` | Converts dataclass response into JSON-safe structure. | `GatewayResponse`. | Dictionary returned by HTTP handler. |
