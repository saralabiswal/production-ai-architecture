# Latency Quality Router Physical Architecture

## Author

| Field | Value |
| --- | --- |
| Name | Sarala Biswal |
| Role | Author / Maintainer |
| LinkedIn | https://www.linkedin.com/in/saralabiswal |
| GitHub | https://github.com/saralabiswal |

This view maps the logical responsibilities to deployable components and stores.

```mermaid
flowchart TB
  subgraph Clients[Clients]
    Web[Product Apps]
    Batch[Batch Jobs]
    Agents[Agent Workflows]
  end

  subgraph Edge[Edge]
    API[API Gateway]
    Auth[Auth / Scope Check]
  end

  subgraph Core[Router Core]
    Service[LatencyQualityService]
    Profiles[Task Profile Resolver]
    Budget[Latency Budget Allocator]
    Routes[Route Planner]
    Cache[Response Cache]
    Retrieval[Context Store]
    Validation[Quality Gate]
  end

  subgraph Providers[Provider Layer]
    Fast[Fast Model]
    Standard[Standard Model]
    Quality[Quality Model]
  end

  subgraph Stores[Stores]
    Policy[Route Policy Store]
    Audit[Audit Log]
    Metrics[Metrics + Traces]
    Eval[Evaluation Registry]
  end

  Web --> API
  Batch --> API
  Agents --> API
  API --> Auth --> Service
  Service --> Profiles
  Service --> Budget
  Service --> Routes
  Service --> Cache
  Service --> Retrieval
  Service --> Validation
  Routes --> Fast
  Routes --> Standard
  Routes --> Quality
  Service --> Audit
  Service --> Metrics
  Service --> Eval
  Policy --> Profiles
  Policy --> Routes
```

## Design Notes

- The MVP stores config in memory; production should load signed route policy.
- Provider routes are behind a stable adapter contract.
- Evaluation and benchmark data should feed route policy updates.

