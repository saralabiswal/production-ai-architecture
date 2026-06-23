# Scenario Physical Architecture

## Author

| Field | Value |
| --- | --- |
| Name | Sarala Biswal |
| Role | Author / Maintainer |
| LinkedIn | https://www.linkedin.com/in/saralabiswal |
| GitHub | https://github.com/saralabiswal |

This view maps responsibilities to deployable components and stores.

```mermaid
flowchart LR
  subgraph Clients[Client Layer]
    App[Application]
  end

  subgraph Runtime[Runtime Layer]
    Service[Service Instances]
    Control[Control Component]
    Worker[Execution Component]
  end

  subgraph Stores[Stateful Stores]
    Config[(Config Store)]
    Audit[(Audit Store)]
  end

  subgraph Ops[Operations]
    Observability[Metrics + Traces + Logs]
  end

  App --> Service --> Control --> Worker
  Control --> Config
  Worker --> Audit
  Service --> Observability
```

## Design Notes

- Explain which components scale horizontally.
- Explain which stores are control-plane dependencies.
- Explain which operational signals are required.

