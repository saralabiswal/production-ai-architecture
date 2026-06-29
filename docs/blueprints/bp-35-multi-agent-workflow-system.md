# BP-35 Multi-agent Workflow System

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
| ID | BP-35 |
| Area | Agentic AI, Platform Ops |
| Difficulty | Hard |
| Source | `T07b_Technical_Architecture_Blueprints_All22.html` |
| Status | Draft |

## Executive Summary

A multi-agent workflow system decomposes a goal into role-specific tasks, executes those tasks through specialized agents, reconciles results, and routes unresolved conflicts to review. The orchestrator must own planning, dependencies, state, retries, review, and audit.

Core principle:

> Multi-agent architecture is coordination architecture: agents do work, but the orchestrator owns correctness boundaries.

## Core Requirements

- Accept workflow goals with tenant and idempotency context.
- Deny unsafe goals before planning.
- Build an explicit task graph with dependencies.
- Execute role-specific agents only when dependencies are complete.
- Block workflows when required agents are missing.
- Detect conflicting agent outputs.
- Route conflicts to human review.
- Audit task count, status, and reason codes.
- Replay duplicate requests without duplicate agent execution.

## Logical Architecture

[Logical architecture diagram](../diagrams/multi-agent-workflow-system/logical.md)

```text
Workflow request
  -> request policy
  -> task graph planner
  -> dependency scheduler
  -> role-specific agents
  -> conflict detection
  -> review if needed
  -> audit
```

## Runtime Flow

[Runtime sequence diagram](../diagrams/multi-agent-workflow-system/runtime-sequence.md)

1. Client submits a workflow request.
2. Service checks idempotency.
3. Request policy denies unsafe goals.
4. Planner creates task graph.
5. Scheduler runs dependency-ready tasks.
6. Agents produce task results.
7. Policy detects result conflicts.
8. Conflicts route to review.
9. Audit records terminal workflow status.

## Failure Handling

| Failure | Expected Behavior |
| --- | --- |
| Unsafe goal | Return `policy_denied` |
| Missing agent role | Return `blocked` |
| Dependency cycle or missing result | Return `blocked` |
| Conflicting outputs | Return `needs_review` |
| Consistent outputs | Return `completed` |
| Duplicate request | Return prior result without duplicate execution |

## Security and Governance

- Use role-specific tool allowlists.
- Persist plans, dependencies, task outputs, and state transitions.
- Validate each agent output before downstream consumption.
- Detect conflict, missing evidence, and low confidence.
- Route unresolved disagreement to human review.
- Trace cost, latency, retries, and tool calls per agent.

## Reference Implementation Shape

The runnable reference lab lives in [examples/agent-workflow/labs/bp-35-multi-agent-workflow-system](../../examples/agent-workflow/labs/bp-35-multi-agent-workflow-system/).

```text
examples/agent-workflow/labs/bp-35-multi-agent-workflow-system/
  README.md
  IMPLEMENTATION_GUIDE.md
  PRODUCTION_HARDENING.md
  production_reference.py
  app/
    service.py
    schemas.py
    policy.py
    planner.py
    agents.py
    scheduler.py
    review.py
    audit.py
  tests/
    test_multi_agent_workflow_system.py
```

## Related Material

- [Multi-agent Workflow System Lab](../../examples/agent-workflow/labs/bp-35-multi-agent-workflow-system/)
- [Multi-agent Workflow System Diagram Package](../diagrams/multi-agent-workflow-system/)
- [Agent Workflow Example](../../examples/agent-workflow/)
