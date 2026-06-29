# AI Coding Agent Lab

## Author

| Field | Value |
| --- | --- |
| Name | Sarala Biswal |
| Role | Author / Maintainer |
| LinkedIn | https://www.linkedin.com/in/saralabiswal |
| GitHub | https://github.com/saralabiswal |

Status: MVP

This lab implements a small, dependency-light AI coding agent for blueprint `BP-01`.

It is intentionally not a fully autonomous software engineer. The agent owns a bounded workflow around file context, proposed patches, deterministic policy, human review, staged tests, idempotency, and stable response shape.

## What It Demonstrates

- explicit target-file scope
- request policy before workspace reads
- sensitive path blocking
- deterministic patch planning
- plan policy before staging
- human review for destructive or high-risk changes
- patch proposal mode by default
- staged workspace validation before commit
- rollback when tests fail
- idempotency for repeated patch requests
- stable result shape for every terminal path

## Module Map

```text
app/
  service.py        coding-agent orchestration and control gates
  schemas.py        request, file context, patch plan, policy, result dataclasses
  policy.py         request and plan policy checks
  planner.py        deterministic patch planner
  workspace.py      in-memory workspace boundary
  testing.py        deterministic staged test runner
  checkpoint.py     idempotency and terminal-result replay
tests/
  test_ai_coding_agent.py
```

## Recommended Code Reading Path

Start with the workflow before reading helper modules:

1. `tests/test_ai_coding_agent.py`: see the expected behaviors first.
2. `app/schemas.py`: understand the request, patch, policy, and result objects.
3. `app/service.py`: read `CodingAgentService.run()` from top to bottom.
4. `app/policy.py`: inspect request policy and plan policy separately.
5. `app/planner.py`: see how a deterministic planner stands in for a model planner.
6. `app/workspace.py`: see how staged changes avoid touching real files.
7. `app/testing.py`: inspect the deterministic validation gate.
8. `app/checkpoint.py`: see how duplicate idempotency keys replay results.

For implementation-level learning, use:

- [Implementation Guide](IMPLEMENTATION_GUIDE.md)
- [Code Calling Sequence](../../../../docs/diagrams/ai-coding-agent/code-calling-sequence.md)
- [HTML Diagram Viewer](../../../../docs/diagrams/ai-coding-agent/diagrams.html)

## Run Tests

From the repository root:

```bash
python3 -m unittest discover -s examples/agent-workflow/labs/bp-01-ai-coding-agent/tests
```

Expected result:

```text
Ran 6 tests
OK
```

## Behavior Examples

Patch proposed:

- `auto_apply = false`
- agent proposes a file change
- workspace is not modified
- response status is `patch_proposed`

Auto-apply safe fix:

- goal asks to fix an addition bug
- planner proposes replacing `return a - b` with `return a + b`
- staged checks pass
- in-memory workspace commits the patch
- response status is `completed`

Forbidden path:

- target file is `.env`
- request policy denies before context loading
- response status is `policy_denied`

Destructive change:

- goal asks to delete a file
- planner proposes a destructive change
- plan policy requires review
- response status is `waiting_review`

Failed checks:

- planner creates a staged `TODO_FAIL` marker
- deterministic checks fail
- live workspace is not committed
- response status is `tests_failed`

Idempotent replay:

- first request commits a safe patch
- second request uses the same idempotency key
- original result is returned with `replayed=true`
- workspace write count does not increase

## Related Blueprint and Pattern

- [BP-01 AI Coding Agent](../../../../docs/blueprints/bp-01-ai-coding-agent.md)
- [Agent Orchestration Pattern](../../../../docs/patterns/agent-orchestration.md)
- [Diagram Package](../../../../docs/diagrams/ai-coding-agent/)
- [Agent Workflow Example](../../)

## Production Hardening

See [PRODUCTION_HARDENING.md](PRODUCTION_HARDENING.md).
