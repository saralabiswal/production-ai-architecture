# Multi-agent Workflow System Implementation Guide

## Author

| Field | Value |
| --- | --- |
| Name | Sarala Biswal |
| Role | Author / Maintainer |
| LinkedIn | https://www.linkedin.com/in/saralabiswal |
| GitHub | https://github.com/saralabiswal |

Use this guide with [MultiAgentWorkflowService.run()](app/service.py) and [test_multi_agent_workflow_system.py](tests/test_multi_agent_workflow_system.py).

## Mental Model

A multi-agent workflow is a coordinated task graph, not a group chat.

```text
Workflow request
  -> request policy
  -> task graph planning
  -> dependency scheduling
  -> role-specific agents
  -> conflict detection
  -> human review if needed
  -> audit
```

The orchestrator owns coordination. Agents own role-specific work.

## Main Gates

1. **Idempotency gate**: duplicate keys return the original workflow decision.
2. **Request policy gate**: unsafe goals are denied before planning.
3. **Planning gate**: the planner produces tasks and dependencies.
4. **Scheduling gate**: agents run only after dependencies complete.
5. **Agent registry gate**: missing agents block the workflow.
6. **Conflict gate**: incompatible agent outputs route to review.
7. **Audit gate**: terminal status, task count, and reason codes are recorded.

## File Roles

| File | Role |
| --- | --- |
| `service.py` | Main orchestration |
| `policy.py` | Request and result-level policy |
| `planner.py` | Task graph construction |
| `scheduler.py` | Dependency-aware execution |
| `agents.py` | Role-specific agents |
| `review.py` | Human-review packet |
| `audit.py` | Evidence record |
| `schemas.py` | Typed contracts |

## Walkthrough

Read the files in this order:

1. `schemas.py`: understand request, task, plan, result, and decision objects.
2. `planner.py`: see how a task graph is created.
3. `agents.py`: inspect role-specific workers.
4. `scheduler.py`: follow dependency execution.
5. `policy.py`: see request denial and conflict detection.
6. `service.py`: connect the full workflow.
7. `tests/test_multi_agent_workflow_system.py`: map each branch to an executable test.

## Learning Exercises

1. Add parallel execution for independent tasks.
2. Add a shared blackboard object with versioned writes.
3. Add retry policy per agent role.
4. Add reviewer resolution outcomes.
5. Add cost and latency budgets per workflow.
