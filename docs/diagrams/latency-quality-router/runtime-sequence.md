# Latency Quality Router Runtime Sequence

## Author

| Field | Value |
| --- | --- |
| Name | Sarala Biswal |
| Role | Author / Maintainer |
| LinkedIn | https://www.linkedin.com/in/saralabiswal |
| GitHub | https://github.com/saralabiswal |

This view shows one request moving through latency-quality routing.

```mermaid
sequenceDiagram
  autonumber
  participant C as Client
  participant S as Router Service
  participant P as Policy
  participant T as Profile
  participant B as Budget
  participant R as Route Planner
  participant K as Cache
  participant X as Context
  participant M as Provider
  participant V as Quality Gate
  participant A as Audit

  C->>S: POST /v1/ai-routing/decide
  S->>S: Resolve identity and trace
  S->>P: Evaluate tenant, risk, data class
  alt Deny or review
    P-->>S: reason codes
    S->>A: Write decision
    S-->>C: policy_denied or waiting_review
  else Allowed
    S->>T: Select task profile
    S->>B: Allocate latency budget
    alt Async required
      B-->>S: async_required
      S->>A: Write async event
      S-->>C: async_queued
    else Synchronous
      S->>R: Select model route
      S->>K: Lookup scoped cache key
      alt Cache hit
        K-->>S: cached output
        S->>A: Write cache-hit event
        S-->>C: completed cached=true
      else Cache miss
        S->>X: Retrieve allowed context depth
        S->>M: Invoke selected provider
        alt Provider timeout
          M-->>S: timeout
          S->>R: Select fallback route
          S->>M: Invoke fallback provider
          M-->>S: fallback output
        else Provider succeeds
          M-->>S: output and usage
        end
        S->>V: Validate schema, citations, grounding
        alt Validation fails
          V-->>S: reason code
          S->>A: Write failed event
          S-->>C: failed
        else Valid
          V-->>S: quality result
          S->>A: Write completed/degraded event
          S-->>C: completed or degraded
        end
      end
    end
  end
```

## Design Notes

- Denied and review-required requests stop before provider calls.
- Tight budgets reduce quality depth before executing expensive stages.
- Provider fallback and quality validation are visible in response status and audit.

