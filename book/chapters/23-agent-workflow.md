# Chapter 23: Agent Workflow

The Agent Workflow reference implementation shows bounded autonomy in code. It is not a fully autonomous agent. It is a workflow service that lets a planner propose steps while policy, tools, checkpoints, and review control execution.

This chapter is a reading guide for planning without surrendering authority.

## The Naive Approach

The naive way to read the agent code is to start with the planner.

Let us look at why that is incomplete.

Figure 23-1. The planner is inside a larger workflow.

```text
Planner
   ^
   |
Request policy -> plan policy -> tools -> checkpoints
```

As shown in Figure 23-1:

1. The planner is not the first gate.
2. Request policy can stop the workflow before planning.
3. Plan policy can stop generated steps before tools.
4. Checkpoints make results replayable.

Why it fails:

| Failure | Severity | Why It Happens | Production Consequence |
| --- | --- | --- | --- |
| Planner-first reading | High | The model-like component is most visible | Readers miss request and plan policy |
| Tools look harmless | High | Tool functions are small | Side-effect boundaries and idempotency are underweighted |
| Checkpoints skipped | High | State store looks like infrastructure | Retry safety is missed |
| Review path missed | Medium | Happy path is easier to read | High-risk goals appear unsupported or ad hoc |

Read the workflow path, not the planner alone.

## Step 1: Read the Contracts

Let us start with data shapes.

Figure 23-2. Workflow contracts define the agent boundary.

```text
WorkflowRequest
       |
       v
PlanStep
       |
       v
ToolResult
       |
       v
WorkflowResult
```

As shown in Figure 23-2:

1. The request carries tenant, user, goal, risk, and idempotency.
2. The plan is structured.
3. Tool results are typed.
4. The final result has a stable status.

Read `app/schemas.py` before `app/service.py`.

## Step 2: Read `AgentWorkflowService.run()`

Let us trace the orchestration method.

Figure 23-3. The workflow gates planning and tools.

```text
Idempotency
    |
    v
Request policy
    |
    v
Plan
    |
    v
Plan policy
    |
    v
Review or tools
    |
    v
Checkpointed result
```

As shown in Figure 23-3:

1. Duplicate requests replay stored results.
2. Unsafe goals stop before planning.
3. Generated plans are checked before tools.
4. Review-required plans do not execute tools.
5. Completed results are saved for replay.

This is the bounded-agent lifecycle.

## Step 3: Read Tools and Tests

Let us connect behavior to executable scenarios.

Figure 23-4. Tests show each terminal path.

```text
test_agent_workflow.py
      |
      +--> completed
      +--> waiting_review
      +--> policy_denied
      +--> replayed
```

As shown in Figure 23-4:

1. Tests prove happy path execution.
2. High-risk goals wait for review.
3. Disallowed tools are denied.
4. Duplicate idempotency keys avoid duplicate tool calls.

The tests explain what production behavior the service protects.

## Production Runtime Flow

Let us walk through the implementation.

1. `WorkflowRequest` enters the service.
2. `CheckpointStore.get_result()` checks idempotency.
3. `evaluate_request()` denies unsafe or review-required goals.
4. The planner creates a bounded plan.
5. `evaluate_plan()` checks tool allowlists and risk.
6. Review-required plans return `waiting_review`.
7. `ToolExecutor.execute()` runs approved tools.
8. The service builds `WorkflowResult`.
9. `CheckpointStore.save_result()` persists replay state.
10. Tests verify each path.

The architecture is small because authority is explicit.

## Key Design Decision: Autonomous Agent or Workflow Service

Option A: autonomous agent

Pros:
- Flexible.
- Easy to demo.
- Less orchestration code.

Cons:
- Policy is hard to enforce.
- Tool calls can duplicate.
- Review and audit become ad hoc.

Option B: workflow service with bounded planner

Pros:
- Request and plan policy are explicit.
- Tools are controlled.
- Checkpoints make retries safe.
- Review is a first-class state.

Cons:
- Plans need schemas.
- Some goals are rejected or paused.
- The system feels less magical.

The reference implementation chooses Option B.

## Back-of-the-Envelope

| Item | Assumption |
| --- | --- |
| Files to master | `schemas.py`, `service.py`, `policy.py`, `tools.py`, `checkpoint.py` |
| Main method | `AgentWorkflowService.run()` |
| Key tests | happy path, review, blocked goal, disallowed tool, idempotency |
| Terminal statuses | completed, waiting_review, policy_denied |

This is the minimum useful agent architecture.

## The Decision We Almost Got Wrong

The tempting decision was to read planner adapters first.

It looked correct because planners feel like the agent. The failure is educational. Cloud planner adapters show how plans are generated, not how they are governed.

The non-obvious problem was that planning is only safe after request policy and only useful before plan policy.

Read `AgentWorkflowService.run()` first.

## Minimum Viable Version

```text
+------------------------------------------------------------+
| MINIMUM VIABLE VERSION                                     |
| Team of 4 - 8 weeks - production in 90 days               |
|                                                            |
| Build this: Request schema, planner boundary, request      |
|             policy, plan policy, tool registry, checkpoint |
|             store, behavior tests                          |
| Defer this: Complex planner adapters and long workflows    |
| Skip this: Tool execution before plan policy               |
| Risk accepted: Limited tool set with explicit review paths |
+------------------------------------------------------------+
```

The reference workflow teaches bounded autonomy before agent complexity.

## Reference Code

Start with `examples/agent-workflow/app/service.py` and `examples/agent-workflow/IMPLEMENTATION_GUIDE.md`. Then read `examples/agent-workflow/tests/test_agent_workflow.py`.

The full index of blueprints, patterns, examples, and labs for this chapter is in [source-map.md](../source-map.md) under `CH-23`.

## Wrap Up

After this chapter, the system can:

- read the Agent Workflow implementation by lifecycle
- see how request and plan policy bound autonomy
- understand tool execution as a controlled step
- use checkpoints to reason about retry safety

It still cannot:

- walk through the evaluation harness as a reusable quality gate

That is the job of the next chapter.

Design principle:

An agent workflow is safe when the workflow owns authority and the planner owns only proposals.
