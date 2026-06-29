# Multi-agent Workflow System Lab

## Author

| Field | Value |
| --- | --- |
| Name | Sarala Biswal |
| Role | Author / Maintainer |
| LinkedIn | https://www.linkedin.com/in/saralabiswal |
| GitHub | https://github.com/saralabiswal |

Status: MVP

This lab implements a small multi-agent workflow system for blueprint `BP-35`.

It demonstrates request policy, dependency planning, role-specific agents, scheduling, conflict detection, human review, audit, and idempotency.

## What It Demonstrates

- explicit task graph planning
- dependency-aware scheduling
- role-specific agent registry
- shared result flow between agents
- blocked workflow handling
- conflicting output review
- audit events
- idempotent replay before duplicate agent execution

## Module Map

```text
app/
  service.py       multi-agent workflow orchestration
  schemas.py       request, task, plan, result, decision, review, and audit dataclasses
  policy.py        request and result policy checks
  planner.py       deterministic task graph builder
  agents.py        role-specific agents and registry
  scheduler.py     dependency-aware task execution
  review.py        conflict-review queue
  audit.py         terminal workflow evidence
tests/
  test_multi_agent_workflow_system.py
```

## Run Tests

```bash
python3 -m unittest discover -s examples/agent-workflow/labs/bp-35-multi-agent-workflow-system/tests
```

Expected:

```text
Ran 7 tests
OK
```

## Related

- [Implementation Guide](IMPLEMENTATION_GUIDE.md)
- [Production Hardening](PRODUCTION_HARDENING.md)
- [Diagram Viewer](../../../../docs/diagrams/multi-agent-workflow-system/diagrams.html)
- [Blueprint BP-35](../../../../docs/blueprints/bp-35-multi-agent-workflow-system.md)
