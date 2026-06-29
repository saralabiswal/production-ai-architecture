# BP-20 Design High Availability and Fault Tolerance for AI Systems

## Author

| Field | Value |
| --- | --- |
| Name | Sarala Biswal |
| Role | Author / Maintainer |
| LinkedIn | https://www.linkedin.com/in/saralabiswal |
| GitHub | https://github.com/saralabiswal |

## Metadata

| Field | Value |
| --- | --- |
| ID | BP-20 |
| Area | Platform Ops |
| Difficulty | Hard |
| Source | `T07b_Technical_Architecture_Blueprints_All22.html` |
| Status | Draft |

## Executive Summary

High availability keeps an AI system usable when instances, zones, dependencies, or providers fail. Fault tolerance is the set of controls that decides whether to retry, shift traffic, degrade, queue, or fail closed.

Core principle:

> Critical control-plane dependencies fail closed; optional dependencies should degrade without taking the system down.

## Core Requirements

- Run gateway instances across multiple zones or regions.
- Track health for instances and dependencies.
- Distinguish critical dependencies from noncritical dependencies.
- Retry another healthy instance when one fails.
- Return explicit completed, degraded, or unavailable status.
- Preserve idempotency across retries.
- Audit attempts, dependency state, and terminal outcome.
- Expose availability and error-budget metrics.

## Logical Architecture

[Logical architecture diagram](../diagrams/high-availability-fault-tolerance/logical.md)

```text
Gateway request
  -> Idempotency check
  -> Critical dependency gate
  -> Noncritical dependency gate
  -> Healthy instance selection
  -> Retry another instance on failure
  -> Audit
  -> Completed/degraded/unavailable response
```

## Runtime Flow

[Runtime sequence diagram](../diagrams/high-availability-fault-tolerance/runtime-sequence.md)

1. Client submits a gateway request.
2. Service checks idempotency key.
3. Critical dependency health is checked.
4. Critical dependency failure returns unavailable without serving.
5. Noncritical dependency failure marks the request degraded.
6. Load balancer chooses a healthy instance.
7. If the instance fails mid-request, another healthy instance is tried.
8. Audit records attempts and final status.

## Failure Handling

| Failure | Expected Behavior |
| --- | --- |
| Critical dependency down | Return `unavailable` |
| Noncritical dependency down | Serve with `degraded` status |
| Preferred instance down | Route to another healthy instance |
| Instance fails mid-request | Retry another healthy instance |
| All instances down | Return `unavailable` |
| Duplicate request | Return prior response without duplicate audit |

## Security and Governance

- Fail closed when identity, policy, or authorization state is unavailable.
- Do not bypass governance to preserve availability.
- Store idempotency state in durable replicated storage.
- Keep audit reliable and reconcile audit streams after outages.
- Use error budgets to guide release and incident decisions.
- Test zone, region, dependency, and provider failure regularly.

## Reference Implementation Shape

The runnable reference lab lives in [examples/ai-gateway/labs/bp-20-high-availability-fault-tolerance](../../examples/ai-gateway/labs/bp-20-high-availability-fault-tolerance/).

```text
examples/ai-gateway/labs/bp-20-high-availability-fault-tolerance/
  README.md
  IMPLEMENTATION_GUIDE.md
  PRODUCTION_HARDENING.md
  production_reference.py
  app/
    service.py
    schemas.py
    topology.py
    balancer.py
    worker.py
    audit.py
  tests/
    test_high_availability_fault_tolerance.py
```

## Related Material

- [High Availability and Fault Tolerance Lab](../../examples/ai-gateway/labs/bp-20-high-availability-fault-tolerance/)
- [High Availability and Fault Tolerance Diagram Package](../diagrams/high-availability-fault-tolerance/)
- [AI Gateway Example](../../examples/ai-gateway/)
