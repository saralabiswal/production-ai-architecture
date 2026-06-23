# Agent Workflow Implementation Guide

## Author

| Field | Value |
| --- | --- |
| Name | Sarala Biswal |
| Role | Author / Maintainer |
| LinkedIn | https://www.linkedin.com/in/saralabiswal |
| GitHub | https://github.com/saralabiswal |

This guide explains how to navigate the Agent Workflow example as an implementation.

Use it with:

- [README.md](README.md) for quick start and behavior summary
- [Code Calling Sequence](../../docs/diagrams/agent-workflow/code-calling-sequence.md) for the numbered runtime flow
- [AgentWorkflowService.run()](app/service.py) as the main code path
- [test_agent_workflow.py](tests/test_agent_workflow.py) as executable proof of behavior

## Mental Model

This example is a bounded agent workflow, not a fully autonomous agent. The agent does not execute tools as soon as it thinks of them.

The system first checks idempotency, evaluates request policy, creates an inspectable plan, evaluates plan policy, optionally waits for human review, executes approved tools, saves checkpoints, and returns a stable result.

```text
WorkflowRequest
  -> idempotency replay check
  -> request policy
  -> bounded plan
  -> plan policy
  -> optional human review
  -> approved tool execution
  -> checkpoints
  -> WorkflowResult
```

## File Roles

| File | Role | Read When |
| --- | --- | --- |
| [app/schemas.py](app/schemas.py) | Request, plan, checkpoint, tool result, and workflow result contracts. | You want the data shapes. |
| [app/service.py](app/service.py) | Planner and main workflow orchestration. | You want the runtime flow. |
| [app/policy.py](app/policy.py) | Request and plan policy checks. | You want to see what blocks or pauses execution. |
| [app/tools.py](app/tools.py) | Tool registry and deterministic local tools. | You want to see how tools are isolated. |
| [app/checkpoint.py](app/checkpoint.py) | In-memory idempotency and result replay. | You want to see duplicate request protection. |
| [app/planners/aws_bedrock.py](app/planners/aws_bedrock.py) | Optional AWS Bedrock planner adapter. | You want to see a cloud LLM produce JSON plan steps. |
| [app/planners/oci_generative_ai.py](app/planners/oci_generative_ai.py) | Optional OCI Generative AI planner adapter. | You want to compare OCI SDK chat objects with Bedrock dictionaries. |
| [tests/test_agent_workflow.py](tests/test_agent_workflow.py) | Behavior scenarios. | You want executable examples. |

## First Reading Pass

Read these in order:

1. [app/schemas.py](app/schemas.py): `WorkflowRequest`, `PlanStep`, `WorkflowResult`
2. [app/service.py](app/service.py): `AgentWorkflowService.run()`
3. [app/policy.py](app/policy.py): `evaluate_request()` and `evaluate_plan()`
4. [app/tools.py](app/tools.py): `ToolExecutor.execute()`
5. [app/checkpoint.py](app/checkpoint.py): `get_result()` and `save_result()`
6. [app/planners/aws_bedrock.py](app/planners/aws_bedrock.py): `AwsBedrockPlanner.plan()`
7. [app/planners/oci_generative_ai.py](app/planners/oci_generative_ai.py): `OciGenerativeAiPlanner.plan()`
8. [tests/test_agent_workflow.py](tests/test_agent_workflow.py): each scenario test

## Step-by-Step Code Walkthrough

| Step | Code to Read | What to Look For | Why It Matters |
| --- | --- | --- | --- |
| 01 | `WorkflowRequest(...)` | Tenant, user, goal, risk tier, idempotency key. | The goal and idempotency key drive the workflow path. |
| 02 | `AgentWorkflowService.run()` | Main orchestration method. | This is the whole workflow lifecycle. |
| 03-05a | `CheckpointStore.get_result()` | Replayed result for duplicate idempotency keys. | Prevents duplicate side effects. |
| 05b-06b | `evaluate_request()` | Blocked terms and review terms. | Unsafe goals stop before planning or execution. |
| 07c-09c | `_result()` and `save_result()` | Policy-denied terminal result. | Denials are still stable and replayable. |
| 07d-08d | `Planner.plan()` | Search/draft steps, optional ticket step. | The plan is visible before tools run. |
| 09d-10d | `evaluate_plan()` | Tool allowlist enforcement. | A planner cannot execute tools outside policy. |
| 11e-13e | review branch in `run()` | `waiting_review` before tool execution. | High-risk workflows pause with a plan but no side effects. |
| 11f-12f | `ToolExecutor.execute()` | Registry lookup, call count, `ToolResult`. | Tools run only after request and plan policy pass. |
| 13f-15f | `_result()` and `save_result()` | Completed result with checkpoints and tool output. | The caller receives traceable workflow evidence. |

## Scenario Walkthroughs

### Happy Path

Goal:

```text
summarize the customer issue and draft a response
```

Expected flow:

```text
idempotency miss
request policy allowed
plan: search_knowledge, draft_response
plan policy allowed
tools execute
status = completed
```

Test: `test_happy_path_executes_bounded_plan`

### Human Review Path

Goal contains:

```text
refund approval
```

Expected flow:

```text
request policy allowed with review_required
plan is generated
tools do not execute
status = waiting_review
```

Test: `test_high_risk_goal_waits_for_review_before_tools`

### Blocked Goal Path

Goal contains:

```text
exfiltrate
```

Expected flow:

```text
request policy denied
planner does not run
tools do not execute
status = policy_denied
```

Test: `test_blocked_goal_is_denied_before_planning`

### Disallowed Tool Path

The service is created with:

```python
AgentWorkflowService(allowed_tools={"search_knowledge"})
```

Expected flow:

```text
request policy allowed
planner creates search_knowledge and draft_response
plan policy denies draft_response
tools do not execute
status = policy_denied
```

Test: `test_disallowed_tool_in_plan_is_denied`

### Idempotency Replay Path

Two requests use the same idempotency key:

```text
idem_123
```

Expected flow:

```text
first request executes tools and stores result
second request returns stored result
second result has replayed = true
tool call counts do not increase
```

Test: `test_idempotency_replays_same_result_without_second_tool_call`

## What to Search For

```text
Sequence 03
Gate 0
Gate 1
Gate 2
Gate 3
waiting_review
policy_denied
tool_not_allowed
idempotency_key
```

## Learning Exercises

1. Add a new blocked term in [app/policy.py](app/policy.py) and confirm planning stops.
2. Add a new review term and confirm the plan is returned but tools do not run.
3. Add a new tool in [app/tools.py](app/tools.py), then add a planner condition that uses it.
4. Create a service with an allowlist that excludes the new tool and confirm plan policy denies it.
5. Add a checkpoint before each policy gate and update the tests to assert it.
