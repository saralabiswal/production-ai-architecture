# Production Hardening Notes

## Author

| Field | Value |
| --- | --- |
| Name | Sarala Biswal |
| Role | Author / Maintainer |
| LinkedIn | https://www.linkedin.com/in/saralabiswal |
| GitHub | https://github.com/saralabiswal |

This MVP demonstrates a bounded agent workflow. A production agent platform needs stronger guarantees around planning, tools, state, review, and recovery.

Reference code sketch: [production_reference.py](production_reference.py)

## Planning

- Replace the deterministic demo planner with a planner that emits a typed, validated plan.
- Require policy review before executing side-effecting tools.
- Version planner prompts, schemas, and tool catalogs.
- Store the original goal, generated plan, selected tools, and policy decisions for traceability.

## Tool Execution

- Define a strict contract for each tool: input schema, output schema, timeout, retry policy, idempotency key, and side-effect classification.
- Separate read-only tools from write tools.
- Use sandboxing for code, browser, shell, and file-system tools.
- Add circuit breakers and rate limits per tool and tenant.

## Checkpoints and State

- Replace in-memory checkpoints with durable workflow state.
- Support replay from checkpoints without duplicating side effects.
- Persist idempotency records atomically.
- Add workflow cancellation and timeout handling.

## Human Review

- Route high-risk plans to reviewer queues before execution.
- Provide reviewers with the goal, proposed plan, tool inputs, policy reason codes, and historical context.
- Require explicit approval for external communication, deletion, financial, legal, medical, or access-changing actions.

## Observability

- Add distributed traces for plan generation, policy checks, tool calls, checkpoints, and review events.
- Emit metrics for tool failure rate, review rate, completion rate, retry rate, and workflow duration.
- Redact sensitive data from logs and traces.

## Evaluation

- Add golden workflows for common goals and high-risk edge cases.
- Evaluate plan validity, tool selection, recovery behavior, and policy compliance.
- Replay historical workflows against new planner and policy versions before rollout.
