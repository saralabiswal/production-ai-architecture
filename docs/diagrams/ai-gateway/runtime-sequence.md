# AI Gateway Runtime Sequence

## Author

| Field | Value |
| --- | --- |
| Name | Sarala Biswal |
| Role | Author / Maintainer |
| LinkedIn | https://www.linkedin.com/in/saralabiswal |
| GitHub | https://github.com/saralabiswal |

This view shows one request moving through the gateway.

```mermaid
sequenceDiagram
  autonumber
  participant C as Client
  participant G as Gateway
  participant P as Policy
  participant B as Budget
  participant R as Router
  participant K as Cache
  participant M as Provider
  participant A as Audit

  C->>G: POST /v1/gateway/chat
  G->>G: Authenticate tenant, app, user, scopes
  G->>P: Evaluate request policy
  Note over G,P: Gate 1: authorization and policy happen before any provider call

  alt Deny or review
    P-->>G: reason codes
    G->>A: Write decision
    G-->>C: policy_denied or waiting_review
  else Allowed
    G->>B: Estimate tokens and check quota
    Note over B,R: Gate 2: budget and routing are deterministic controls
    alt Budget exhausted
      B-->>G: budget_exhausted
      G->>A: Write denial
      G-->>C: policy_denied
    else Budget approved
      G->>R: Select provider/model route
      R-->>G: route, timeout, fallback
      G->>K: Lookup scoped cache key
      Note over R,K: Gate 3: cache keys include tenant, route, model, and policy version

      alt Cache hit
        K-->>G: cached response
        G->>A: Write cache-hit event
        G-->>C: completed cached=true
      else Cache miss
        G->>M: Invoke selected model
        Note over M,A: Gate 4: provider outputs are costed, validated, and audited
        alt Provider fails
          M-->>G: timeout/error
          G->>R: Select fallback route
          G->>M: Invoke fallback model
          M-->>G: fallback response
          G->>A: Write degraded event
          G-->>C: degraded response
        else Provider succeeds
          M-->>G: output and usage
          G->>B: Record actual usage
          G->>A: Write completed event
          G-->>C: completed response
        end
      end
    end
  end
```

## Design Notes

- Denied, review, and exhausted-budget requests stop before provider calls.
- Cache hits still produce audit events.
- Provider fallback is visible as a degraded response.
