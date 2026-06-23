# AI Coding Agent Implementation Guide

## Author

| Field | Value |
| --- | --- |
| Name | Sarala Biswal |
| Role | Author / Maintainer |
| LinkedIn | https://www.linkedin.com/in/saralabiswal |
| GitHub | https://github.com/saralabiswal |

This guide explains how to navigate the AI Coding Agent lab as an implementation, not just as a runnable demo.

Use it with:

- [README.md](README.md) for quick start and behavior examples
- [Code Calling Sequence](../../../../docs/diagrams/ai-coding-agent/code-calling-sequence.md) for the numbered runtime flow
- [CodingAgentService.run()](app/service.py) as the main code path
- [test_ai_coding_agent.py](tests/test_ai_coding_agent.py) as executable proof of behavior

## How to Use This Guide

Do not read the files alphabetically. Read the request path first, then inspect the helper modules that support each gate.

Recommended setup:

1. Open this guide.
2. Open [docs/diagrams/ai-coding-agent/code-calling-sequence.md](../../../../docs/diagrams/ai-coding-agent/code-calling-sequence.md).
3. Open [app/service.py](app/service.py).
4. Search the code for `Sequence 01`, `Sequence 04`, `Gate 1`, `Gate 2`, and so on.
5. After each section, run or inspect the matching test in [tests/test_ai_coding_agent.py](tests/test_ai_coding_agent.py).

The comments in the code use this format:

```text
Sequence XX: maps code to the code-calling sequence diagram.
Purpose: explains why the method exists.
Gate N: marks an important coding-agent control decision.
```

## Mental Model

The coding agent is a bounded workflow around source changes.

It does not directly edit files because a model suggested a change. It first checks request policy, loads explicit file context, produces a patch plan, checks the plan, optionally waits for review, stages the patch, runs deterministic checks, and only then commits the staged workspace.

Main idea:

```text
Coding request
  -> idempotency check
  -> request policy
  -> scoped file context
  -> patch planner
  -> plan policy
  -> review or patch proposal
  -> staged workspace
  -> deterministic tests
  -> commit or rollback
  -> stable result
```

## File Roles

| File | Role | Read When |
| --- | --- | --- |
| [tests/test_ai_coding_agent.py](tests/test_ai_coding_agent.py) | Executable scenarios | You want the fastest behavior overview. |
| [app/schemas.py](app/schemas.py) | Request, patch, policy, and result contracts | You want to understand the data moving through the workflow. |
| [app/service.py](app/service.py) | Main orchestrator | You want the architecture in executable form. |
| [app/policy.py](app/policy.py) | Request and plan policy | You want safety boundaries before reads and writes. |
| [app/planner.py](app/planner.py) | Deterministic patch planner | You want to see where a production model planner would sit. |
| [app/workspace.py](app/workspace.py) | In-memory workspace | You want to understand staging and commit behavior. |
| [app/testing.py](app/testing.py) | Staged validation | You want to see why failed tests do not write files. |
| [app/checkpoint.py](app/checkpoint.py) | Idempotency replay | You want duplicate request behavior. |

## First Reading Pass

Read these methods in order:

1. [tests/test_ai_coding_agent.py](tests/test_ai_coding_agent.py): scenario setup and expected outcomes
2. [app/schemas.py](app/schemas.py): `CodingRequest`, `ChangePlan`, and `CodingResult`
3. [app/service.py](app/service.py): `CodingAgentService.run()`
4. [app/policy.py](app/policy.py): `evaluate_request()` and `evaluate_plan()`
5. [app/planner.py](app/planner.py): `CodingPlanner.plan()`
6. [app/workspace.py](app/workspace.py): `snapshot()`, `stage()`, and `commit()`
7. [app/testing.py](app/testing.py): `DeterministicTestRunner.run()`
8. [app/checkpoint.py](app/checkpoint.py): `get_result()` and `save_result()`

## Step-by-Step Code Walkthrough

| Step | Code to Read | What to Look For | Why It Matters |
| --- | --- | --- | --- |
| 01 | `tests/test_ai_coding_agent.py -> request()` | Builds the typed coding request. | Tests show the external contract before implementation details. |
| 02 | `service.py -> CodingAgentService.run()` | Main method; read top to bottom. | This is where the architecture becomes executable. |
| 03 | `checkpoint.py -> get_result()` | Idempotency replay before planning. | Repeated requests must not apply the same patch twice. |
| 04 | `policy.py -> evaluate_request()` | Goal and target-file checks. | Unsafe goals and sensitive paths stop before workspace reads. |
| 06 | `workspace.py -> snapshot()` | Loads only requested file context. | The planner receives bounded context, not the whole repository. |
| 07 | `planner.py -> plan()` | Generates proposed file changes. | Planning creates inspectable intent, not permission to write. |
| 08 | `policy.py -> evaluate_plan()` | Checks generated changes against requested scope. | A model cannot expand file scope without deterministic approval. |
| 09 | `service.py -> waiting_review / patch_proposed` | Terminal paths before staging. | Review and proposal-only mode are valid safe outcomes. |
| 10 | `workspace.py -> stage()` | Applies changes to a copy. | Live files remain unchanged before tests pass. |
| 11 | `testing.py -> run()` | Compiles staged Python and checks failure markers. | Deterministic checks guard the commit boundary. |
| 13 | `workspace.py -> commit()` | Publishes staged content after checks pass. | Commit happens only after policy and tests pass. |
| 14 | `checkpoint.py -> save_result()` | Stores terminal result for replay. | Retries return the original result. |

## Code Calling Sequence

Use [docs/diagrams/ai-coding-agent/code-calling-sequence.md](../../../../docs/diagrams/ai-coding-agent/code-calling-sequence.md) while reading [CodingAgentService.run()](app/service.py).

## Main Method

Read [CodingAgentService.run()](app/service.py) in one sitting.

It has six control gates:

1. **Idempotency gate**: repeated keys return the original result before planning.
2. **Request policy gate**: blocked goals and sensitive paths stop before workspace reads.
3. **Plan policy gate**: proposed file changes are checked before staging.
4. **Review gate**: high-risk or destructive changes wait for human approval.
5. **Patch proposal gate**: default mode returns the patch without committing.
6. **Test gate**: staged checks must pass before the in-memory workspace commits.

## Scenario Walkthroughs

### Safe Bug Fix

Expected result:

- status is `completed`
- planner proposes `return a + b`
- deterministic checks pass
- workspace write count becomes `1`

Test to read:

- `test_auto_apply_fix_bug_updates_workspace_after_tests_pass()`

### Patch Proposal

Expected result:

- status is `patch_proposed`
- patch appears in the result
- live workspace still contains the original bug

Test to read:

- `test_default_mode_proposes_patch_without_workspace_write()`

### Forbidden Path

Expected result:

- status is `policy_denied`
- reason includes `forbidden_path:.env`
- planner never receives file context

Test to read:

- `test_forbidden_path_is_denied_before_workspace_context_loading()`

### Destructive Change

Expected result:

- status is `waiting_review`
- plan contains a destructive change
- workspace is unchanged

Test to read:

- `test_destructive_change_waits_for_human_review()`

### Failed Checks

Expected result:

- status is `tests_failed`
- staged patch is not committed
- workspace remains unchanged

Test to read:

- `test_failed_staged_tests_do_not_commit_patch()`

## Learning Exercises

1. Add a maximum line-change policy.
2. Add a separate `review_required` result for authentication-related files.
3. Add a fake pull-request adapter that stores title, summary, and diff.
4. Add a per-tenant allowed-path policy.
5. Add a second test command that checks documentation files.
