# Multi-agent Workflow System Code Calling Sequence

## Author

| Field | Value |
| --- | --- |
| Name | Sarala Biswal |
| Role | Author / Maintainer |
| LinkedIn | https://www.linkedin.com/in/saralabiswal |
| GitHub | https://github.com/saralabiswal |

```mermaid
sequenceDiagram
  autonumber
  participant Test as test_multi_agent_workflow_system.py
  participant Req as WorkflowRequest
  participant Service as MultiAgentWorkflowService
  participant Policy as WorkflowPolicy
  participant Planner as MultiAgentPlanner
  participant Scheduler as AgentScheduler
  participant Agent as AgentRegistry and Agents
  participant Review as WorkflowReviewQueue
  participant Audit as AuditLog

  Test->>Req: 01. WorkflowRequest(...)
  Test->>Service: 02. run(request)
  Service->>Service: 03. check idempotency result
  Service->>Policy: 04. evaluate_request(request)
  Service->>Planner: 05. plan(request)
  Service->>Scheduler: 06. run(request, plan)
  Scheduler->>Agent: 07. get(role) and run task
  Agent-->>Scheduler: 08. AgentResult
  Scheduler-->>Service: 09. status, results, reasons
  Service->>Policy: 10. evaluate_results(results)
  opt conflict
    Service->>Review: 11. enqueue(request, reasons)
  end
  Service->>Audit: 12. write(request, status, results, reasons)
  Service-->>Test: 13. WorkflowDecision
```

## Method Table

| Step | Method | Purpose | Input | Output |
| --- | --- | --- | --- | --- |
| 01 | `WorkflowRequest(...)` | Build one workflow request. | Goal and tenant. | Request object. |
| 02 | `MultiAgentWorkflowService.run()` | Orchestrate policy, planning, scheduling, review, and audit. | Workflow request. | Workflow decision. |
| 04 | `WorkflowPolicy.evaluate_request()` | Deny unsafe goals early. | Request. | Allowed flag and reasons. |
| 05 | `MultiAgentPlanner.plan()` | Build task graph. | Request. | Workflow plan. |
| 06 | `AgentScheduler.run()` | Execute tasks by dependency order. | Request and plan. | Results and reasons. |
| 07 | `AgentRegistry.get()` | Find role-specific agent. | Role. | Agent or missing role. |
| 10 | `WorkflowPolicy.evaluate_results()` | Detect conflicts across agent outputs. | Agent results. | Status and reasons. |
| 11 | `WorkflowReviewQueue.enqueue()` | Create human-review packet. | Request and reasons. | Review packet. |
| 12 | `AuditLog.write()` | Persist workflow evidence. | Request, status, results, reasons. | Audit event. |
