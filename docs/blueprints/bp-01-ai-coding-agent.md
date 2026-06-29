# BP-01 Design an AI Coding Agent

## Author

| Field | Value |
| --- | --- |
| Name | Sarala Biswal |
| Role | Author / Maintainer |
| LinkedIn | https://www.linkedin.com/in/saralabiswal |
| GitHub | https://github.com/saralabiswal |

## Metadata

| Field | Value |
| --- | --- |
| ID | BP-01 |
| Area | Agentic AI |
| Difficulty | Hard |
| Source | `T07a_Technical_Architecture_Blueprints_All15.html` |
| Status | Draft |

## Executive Summary

An AI coding agent helps engineers modify software by reading bounded repository context, proposing patches, running checks, and preparing reviewable changes.

The production challenge is not simply generating code. The difficult parts are workspace isolation, source-control safety, file-scope policy, command policy, patch review, deterministic tests, secret protection, auditability, and rollback. The model may propose a change, but deterministic services must decide what the agent can read, modify, execute, commit, or publish for review.

## Problem Definition

The system must accept a coding goal such as "fix this bug" or "add comments to this module", inspect only approved files, produce an understandable patch, validate it, and return either a proposed patch, a pull request, a review state, or a denial.

The design must handle:

- untrusted user goals
- sensitive repository files
- ambiguous file scope
- model-generated commands
- destructive edits
- flaky or expensive tests
- duplicate retries
- review and rollback ownership
- audit trails for generated code

## Core Requirements

### Functional Requirements

- Accept a user goal, repository or workspace scope, target files, and risk metadata.
- Enforce policy before reading files.
- Load bounded source context.
- Generate an inspectable patch plan.
- Enforce plan policy before staging or applying changes.
- Stage changes in an isolated workspace.
- Run deterministic checks and approved tests.
- Return a stable response with status, patch summary, tests, policy decisions, and trace ID.
- Support idempotency so retries do not duplicate writes or pull requests.
- Route high-risk or destructive changes to human review.

### Non-Functional Requirements

- Prevent access to secrets and sensitive files.
- Keep model context bounded and auditable.
- Avoid direct writes to protected branches.
- Preserve tenant, user, repository, branch, and request identity.
- Provide full audit evidence for every terminal path.
- Make failures explicit: denied, waiting review, patch proposed, tests failed, completed.
- Keep costs bounded through file limits, token budgets, and test budgets.

## Logical Architecture

[Logical architecture diagram](../diagrams/ai-coding-agent/logical.md)

```text
User / Issue
-> Coding Agent API
-> Identity and repository authorization
-> Request policy
-> Workspace context loader
-> Patch planner
-> Plan policy
-> Human review gate
-> Sandbox patch applier
-> Test runner
-> Pull request / patch result
-> Audit, traces, evaluation samples
```

Key principle:

> The model proposes code changes. Deterministic services control scope, policy, tests, commit, review, and audit.

## Technical Architecture

[Physical architecture diagram](../diagrams/ai-coding-agent/physical.md)

| Component | Responsibility |
| --- | --- |
| Coding Agent API | Accept coding task, repository scope, target files, risk, idempotency key |
| Identity Service | Resolve user, tenant, repository permissions, branch permissions |
| Request Policy | Deny unsafe goals and forbidden paths before context loading |
| Context Loader | Read only policy-approved files and summaries |
| Patch Planner | Generate proposed file changes and test commands |
| Plan Policy | Enforce changed files, diff size, destructive changes, command allowlist |
| Sandbox Workspace | Apply patches away from the real working tree |
| Test Runner | Run static checks and approved tests with controlled permissions |
| Review Service | Route high-risk diffs to code owners or security reviewers |
| Source Control Adapter | Create branch, commit, and pull request after checks pass |
| Audit Log | Record request, policy, file hashes, patch hash, tests, reviewer, trace |
| Evaluation System | Score patch correctness, safety, review outcomes, test reliability |

## Runtime Flow

[Runtime sequence diagram](../diagrams/ai-coding-agent/runtime-sequence.md)

1. Caller submits a coding goal, target files, repository scope, and idempotency key.
2. The service checks whether the idempotency key already has a terminal result.
3. Identity and repository authorization are resolved.
4. Request policy denies unsafe goals and sensitive paths before file reads.
5. The context loader reads only approved files and metadata.
6. The planner produces an inspectable patch plan.
7. Plan policy checks changed files, destructive edits, diff size, and commands.
8. If review is required, the system returns `waiting_review`.
9. If auto-apply is disabled, the system returns `patch_proposed`.
10. If auto-apply is allowed, the patch is staged in a sandbox workspace.
11. Static checks and approved tests run against the staged workspace.
12. If tests fail, the staged patch is discarded and the system returns `tests_failed`.
13. If tests pass, the patch is committed to a branch or returned as a patch artifact.
14. Audit, trace, metrics, and evaluation samples are written.
15. The service returns a stable result with status, policy, patch, tests, and trace ID.

## Data Model

### Coding Request

```json
{
  "tenant_id": "tnt_demo",
  "user_id": "usr_1",
  "request_id": "req_1",
  "repository": "payments-service",
  "goal": "fix the addition bug in calculator.py",
  "target_files": ["calculator.py"],
  "risk_tier": "standard",
  "auto_apply": false,
  "idempotency_key": "idem_123"
}
```

### Patch Plan

```json
{
  "goal_summary": "fix the addition bug in calculator.py",
  "changes": [
    {
      "path": "calculator.py",
      "summary": "Fix addition logic.",
      "destructive": false,
      "before_hash": "sha256:...",
      "after_hash": "sha256:..."
    }
  ],
  "test_commands": ["unit:calculator"],
  "review_required": false
}
```

### Result Statuses

| Status | Meaning |
| --- | --- |
| `policy_denied` | Request or plan failed deterministic policy |
| `waiting_review` | Human approval required before patch application |
| `patch_proposed` | Patch returned without committing changes |
| `tests_failed` | Staged patch failed validation and was not committed |
| `completed` | Patch passed policy and checks, then was committed or published |

## API, Tool, and Event Contracts

### Request Contract

```http
POST /v1/coding-agent/tasks
Authorization: Bearer <token>
Idempotency-Key: idem_123
Content-Type: application/json
```

```json
{
  "goal": "add comments to the cache module",
  "repository": "agentic-system-architecture",
  "target_files": ["examples/ai-gateway/app/cache.py"],
  "risk_tier": "standard",
  "auto_apply": false
}
```

### Response Contract

```json
{
  "request_id": "req_1",
  "status": "patch_proposed",
  "policy_decision": {
    "allowed": true,
    "review_required": false,
    "reason_codes": []
  },
  "changed_files": ["examples/ai-gateway/app/cache.py"],
  "test_results": [],
  "trace_id": "trace_abc123"
}
```

## Failure Handling

- Duplicate idempotency keys return the original terminal result.
- Forbidden paths are denied before context loading.
- Unrequested file changes are denied by plan policy.
- Destructive changes require review.
- Failed staged tests discard the patch.
- Sandbox timeouts return a typed failure status.
- Source-control failures do not retry unsafe writes blindly.
- Audit write failures should block high-risk completions or route to review.

## Security, Privacy, and Policy

Coding agents have unusually high blast radius because they can change software. Production policy should include:

- repository authorization
- branch protection awareness
- forbidden path rules
- secret scanning before and after generation
- command allowlists
- dependency-change review
- security-sensitive path review
- maximum diff size
- model context redaction
- reviewer approval for high-risk changes

Never send `.env`, credentials, private keys, tokens, or production secrets to model context.

## Observability

Track:

- request status
- policy-denial reason
- review-required rate
- files read and changed
- patch size
- test duration
- test failure rate
- sandbox failure rate
- pull-request creation rate
- reviewer rejection rate
- rollback rate
- model route and prompt version
- cost per accepted patch

Every task should have a trace ID spanning context loading, planning, policy, staging, tests, source control, and audit.

## Evaluation

Maintain golden coding tasks by category:

- bug fix
- documentation/comment improvement
- test generation
- refactor
- dependency update
- migration
- security fix

Evaluate:

- patch correctness
- minimality
- test pass rate
- unsafe file access
- unrequested scope expansion
- reviewer acceptance rate
- regression rate after merge

Model and policy changes should be blocked if unsafe diff rate, failed test rate, or reviewer rejection rate increases beyond thresholds.

## Cost and Latency Trade-Offs

Coding agents are often asynchronous. Optimize for correctness and reviewability before raw latency.

Useful trade-offs:

- summarize large files before sending context
- retrieve only target-file neighborhoods
- use smaller models for classification and larger models for patch planning
- run cheap static checks before expensive integration tests
- return `patch_proposed` quickly and run deeper validation asynchronously
- use cached repository indexes for symbol search

## Runnable Reference

The runnable reference lab lives in [examples/agent-workflow/labs/bp-01-ai-coding-agent](../../examples/agent-workflow/labs/bp-01-ai-coding-agent/).

Use the [AI Coding Agent diagram package](../diagrams/ai-coding-agent/) and [code calling sequence](../diagrams/ai-coding-agent/code-calling-sequence.md) while reading the lab.

The lab demonstrates:

- request policy before workspace reads
- deterministic patch planning
- plan policy before staging
- review gates for destructive changes
- staged tests before commit
- rollback on failed checks
- idempotent replay

## Design Review Questions

- What files can the agent read before policy approval?
- Can the agent expand file scope after planning?
- Which commands are allowed in the sandbox?
- What changes require code-owner or security review?
- Does the system ever write directly to protected branches?
- What happens when tests fail after a patch is generated?
- How are generated patches evaluated over time?
- Can every merged patch be traced back to request, model, policy, and reviewer?

## References

- [Agent Orchestration Pattern](../patterns/agent-orchestration.md)
- [Agent Workflow Example](../../examples/agent-workflow/)
- [AI Coding Agent Lab](../../examples/agent-workflow/labs/bp-01-ai-coding-agent/)
- [AI Coding Agent Diagrams](../diagrams/ai-coding-agent/)
