# Agent Workflow Code Calling Sequence

## Author

| Field | Value |
| --- | --- |
| Name | Sarala Biswal |
| Role | Author / Maintainer |
| LinkedIn | https://www.linkedin.com/in/saralabiswal |
| GitHub | https://github.com/saralabiswal |

This view maps the Agent Workflow architecture to `examples/agent-workflow/app/`.

```mermaid
sequenceDiagram
  autonumber
  participant Test as test_agent_workflow.py
  participant Req as WorkflowRequest
  participant S as AgentWorkflowService
  participant Store as CheckpointStore
  participant Policy as policy.py
  participant Planner as Planner
  participant Tools as ToolExecutor

  Test->>Req: 01. WorkflowRequest(...)
  Test->>S: 02. run(request)
  S->>Store: 03. get_result(idempotency_key)
  alt Replayed request
    Store-->>S: 04a. WorkflowResult(replayed=true)
    S-->>Test: 05a. replayed result
  else New request
    Store-->>S: 04b. None
    S->>Policy: 05b. evaluate_request(request)
    Policy-->>S: 06b. PolicyDecision
    alt Request denied
      S->>S: 07c. _result(policy_denied)
      S->>Store: 08c. save_result(...)
      S-->>Test: 09c. WorkflowResult
    else Request allowed
      S->>Planner: 07d. plan(request)
      Planner-->>S: 08d. list[PlanStep]
      S->>Policy: 09d. evaluate_plan(plan, allowed_tools)
      Policy-->>S: 10d. PolicyDecision
      alt Review required
        S->>S: 11e. _result(waiting_review)
        S->>Store: 12e. save_result(...)
        S-->>Test: 13e. WorkflowResult
      else Execute plan
        loop Each PlanStep
          S->>Tools: 11f. execute(step)
          Tools-->>S: 12f. ToolResult
        end
        S->>S: 13f. _result(completed)
        S->>Store: 14f. save_result(...)
        S-->>Test: 15f. WorkflowResult
      end
    end
  end
```

## Method Table

| Step | Method | Purpose | Input | Output |
| --- | --- | --- | --- | --- |
| 01 | `WorkflowRequest(...)` | Build the typed workflow request. | Tenant, user, request ID, goal, risk, idempotency key. | `WorkflowRequest`. |
| 02 | `AgentWorkflowService.run()` | Orchestrate the workflow. | `WorkflowRequest`. | `WorkflowResult`. |
| 03 | `CheckpointStore.get_result()` | Prevent duplicate side effects for repeated idempotency keys. | Optional idempotency key. | Stored `WorkflowResult` or `None`. |
| 05b | `evaluate_request()` | Stop blocked or high-risk goals before tool execution. | `WorkflowRequest`. | `PolicyDecision`. |
| 07d | `Planner.plan()` | Create an inspectable bounded tool plan. | `WorkflowRequest`. | `list[PlanStep]`. |
| 09d | `evaluate_plan()` | Ensure the generated plan only uses allowed tools. | Plan steps and allowed tool set. | `PolicyDecision`. |
| 11f | `ToolExecutor.execute()` | Execute one approved tool step through the registry. | `PlanStep`. | `ToolResult`. |
| 07c/11e/13f | `AgentWorkflowService._result()` | Build the stable response object. | Status, decision, plan, results, checkpoints. | `WorkflowResult`. |
| 08c/12e/14f | `CheckpointStore.save_result()` | Persist the terminal result for idempotent replay. | Idempotency key and result. | Stored result. |
