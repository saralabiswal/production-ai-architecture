# AI Coding Agent Code Calling Sequence

## Author

| Field | Value |
| --- | --- |
| Name | Sarala Biswal |
| Role | Author / Maintainer |
| LinkedIn | https://www.linkedin.com/in/saralabiswal |
| GitHub | https://github.com/saralabiswal |

This view maps blueprint `BP-01` to the concrete methods in `examples/agent-workflow/labs/bp-01-ai-coding-agent`.

```mermaid
sequenceDiagram
  autonumber
  participant Test as test_ai_coding_agent.py
  participant Req as CodingRequest
  participant S as CodingAgentService
  participant Store as CheckpointStore
  participant Policy as policy.py
  participant WS as InMemoryWorkspace
  participant Planner as CodingPlanner
  participant Runner as DeterministicTestRunner

  Test->>Req: 01. CodingRequest(...)
  Test->>S: 02. run(request)
  S->>Store: 03. get_result(idempotency_key)
  alt Replayed request
    Store-->>S: CodingResult(replayed=true)
    S-->>Test: replayed result
  else New request
    Store-->>S: None
    S->>Policy: 04. evaluate_request(request)
    alt Request denied
      S->>S: 05a. _result(policy_denied)
      S-->>Test: policy_denied
    else Request allowed
      S->>WS: 06. snapshot(target_files)
      WS-->>S: list[FileContext]
      S->>Planner: 07. plan(request, contexts)
      Planner-->>S: ChangePlan
      S->>Policy: 08. evaluate_plan(plan, request)
      alt Review required
        S->>S: 09a. _result(waiting_review)
        S-->>Test: waiting_review
      else Proposal only
        S->>S: 09b. _result(patch_proposed)
        S-->>Test: patch_proposed
      else Auto apply
        S->>WS: 10. stage(plan.changes)
        S->>Runner: 11. run(staged_files, changed_paths)
        alt Tests fail
          S->>S: 12a. _result(tests_failed)
          S-->>Test: tests_failed
        else Tests pass
          S->>WS: 13. commit(staged_files)
          S->>Store: 14. save_result(...)
          S-->>Test: completed
        end
      end
    end
  end
```

## Method Table

| Step | Method | Purpose | Input | Output |
| --- | --- | --- | --- | --- |
| 01 | `CodingRequest(...)` | Build the typed coding-agent request. | Tenant, user, request ID, goal, target files, risk, apply mode. | `CodingRequest`. |
| 02 | `CodingAgentService.run()` | Orchestrate the bounded coding workflow. | `CodingRequest`. | `CodingResult`. |
| 03 | `CheckpointStore.get_result()` | Prevent duplicate writes for repeated idempotency keys. | Optional idempotency key. | Stored `CodingResult` or `None`. |
| 04 | `evaluate_request()` | Stop unsafe goals and sensitive paths before workspace reads. | `CodingRequest`. | `PolicyDecision`. |
| 06 | `InMemoryWorkspace.snapshot()` | Load explicit file context for planning. | Target files. | `list[FileContext]`. |
| 07 | `CodingPlanner.plan()` | Produce an inspectable patch plan. | Request and file contexts. | `ChangePlan`. |
| 08 | `evaluate_plan()` | Ensure generated changes stay inside allowed scope. | Plan and request. | `PolicyDecision`. |
| 10 | `InMemoryWorkspace.stage()` | Apply proposed changes to an isolated staged copy. | `list[FileChange]`. | Staged files dictionary. |
| 11 | `DeterministicTestRunner.run()` | Validate staged files before commit. | Staged files and changed paths. | `list[TestResult]`. |
| 13 | `InMemoryWorkspace.commit()` | Publish staged files only after tests pass. | Staged files dictionary. | Workspace updated. |
| 05a/09a/09b/12a | `CodingAgentService._result()` | Build one stable terminal result shape. | Status, decision, plan, tests, checkpoints. | `CodingResult`. |
