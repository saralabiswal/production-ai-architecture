# AI Gateway Physical Architecture

## Author

| Field | Value |
| --- | --- |
| Name | Sarala Biswal |
| Role | Author / Maintainer |
| LinkedIn | https://www.linkedin.com/in/saralabiswal |
| GitHub | https://github.com/saralabiswal |

This view maps gateway responsibilities to deployable components and stores.

```mermaid
flowchart LR
  subgraph Clients[Client Layer]
    Apps[Product Apps]
    Tools[Internal Tools]
    Jobs[Batch Jobs]
  end

  subgraph Edge[Edge Layer]
    LB[Load Balancer]
    API[API Gateway]
  end

  subgraph Runtime[AI Gateway Runtime]
    Instances[Stateless Gateway Instances]
    Auth[Auth Middleware]
    Policy[Policy Engine]
    Budget[Budget Service]
    Router[Route Planner]
    CacheMgr[Cache Manager]
    Adapter[Provider Adapter Layer]
    Validator[Response Validator]
  end

  subgraph Stores[Stateful Stores]
    PolicyStore[(Policy Store)]
    RouteStore[(Route Config Store)]
    Cache[(Tenant-Scoped Cache)]
    Ledger[(Cost Ledger)]
    Audit[(Audit Log)]
    Health[(Provider Health)]
  end

  subgraph Providers[Model Provider Layer]
    ExternalA[External Provider A]
    ExternalB[External Provider B]
    Internal[Internal Model Endpoint]
  end

  subgraph Ops[Operations]
    Obs[Metrics + Traces + Logs]
    Alerts[Alerts]
    Replay[Evaluation Replay]
    Reports[Cost Reports]
  end

  Apps --> LB
  Tools --> LB
  Jobs --> LB
  LB --> API --> Instances

  Instances --> Auth --> Policy --> Budget --> Router
  Router --> CacheMgr
  Router --> Adapter
  Adapter --> Validator

  Policy --> PolicyStore
  Router --> RouteStore
  CacheMgr --> Cache
  Budget --> Ledger
  Validator --> Audit
  Router --> Health

  Adapter --> ExternalA
  Adapter --> ExternalB
  Adapter --> Internal

  Instances --> Obs
  Validator --> Obs
  Obs --> Alerts
  Audit --> Replay
  Ledger --> Reports
```

## Design Notes

- Gateway instances should be stateless where possible.
- Durable control state belongs in policy, route, cache, cost, health, and audit stores.
- Provider access is isolated behind adapters.
- Operations receives production signals from both gateway instances and response validation.

