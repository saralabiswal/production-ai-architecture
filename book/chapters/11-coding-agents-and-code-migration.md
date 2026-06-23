# Chapter 11: Coding Agents and Code Migration

A platform team uses an AI agent to migrate services from one logging library to another. The agent updates 80 repositories in a dry run. The patches compile in most services. Then security review finds that one patch changed a file outside the approved migration scope and another removed a redaction helper because tests still passed.

The agent did not need a better prompt. It needed repository controls.

Coding agents and migration systems operate on production assets. Source code is not text. It is an executable system with owners, tests, secrets, branch protections, and rollback requirements.

## The Naive Approach

The naive design gives the agent repository access and asks for a patch.

Let us look at the basic flow.

Figure 11-1. The naive coding agent reads, edits, and returns a patch.

```text
Coding goal
    |
    v
Agent reads repo
    |
    v
Generated patch
    |
    v
Apply or merge
```

As shown in Figure 11-1:

1. The agent receives a goal.
2. It reads repository context.
3. It generates a patch.
4. The patch is applied or proposed.

This works for a local experiment. It fails for shared repositories.

Why it fails:

| Failure | Severity | Why It Happens | Production Consequence |
| --- | --- | --- | --- |
| Unauthorized file access | Critical | The agent reads outside approved scope | Secrets or sensitive code can enter model context |
| Unsafe code changes | Critical | Generated patches bypass policy or ownership | Security-critical behavior can change without approval |
| Missing rollback evidence | High | Patch, tests, and file hashes are not recorded | Failed migrations cannot be reconstructed or reverted safely |
| Weak test gates | High | Tests are optional or chosen by the model | Broken generated code reaches review or merge |
| Duplicate migration effects | Medium | Retries create repeated branches or pull requests | Review queues and CI systems receive duplicate work |
| Overbroad migration scope | Medium | Whole repositories are changed by default | Small recipe changes become large risky diffs |

The naive design is fine for a sandbox. Production needs scope, review, tests, and audit.

## Step 1: Bound Repository Context

Let us put repository access behind policy.

Figure 11-2. The agent reads only approved files.

```text
Migration request
        |
        v
Repository policy
        |
        v
Approved file snapshot
        |
        v
Planner
```

As shown in Figure 11-2:

1. The request names repository, branch, migration, and target files.
2. Policy denies forbidden paths before any read.
3. The context loader snapshots approved files only.
4. File hashes are recorded for audit and rollback.

The model cannot leak a secret it never sees. Scope is the first safety control.

## Step 2: Treat Generated Code as Untrusted Output

Let us move from generation to review.

Figure 11-3. Generated changes pass through static review and test gates.

```text
Generated patch
      |
      v
Static review
      |
      v
Test gate
      |
      v
Review-ready patch or denial
```

As shown in Figure 11-3:

1. Static review checks changed files, diff size, forbidden patterns, and required tests.
2. Warning findings route to human review.
3. Blocker findings deny the patch.
4. Tests run before merge or pull request completion.

Code generation is not code approval. The generator proposes. Repository controls decide.

## Step 3: Add Migration Recipes and Rollback

Let us make large-scale migration repeatable.

Figure 11-4. Migration recipes constrain repeated changes.

```text
Approved recipe
      |
      v
Scoped transform
      |
      v
Patch, tests, review, rollback record
```

As shown in Figure 11-4:

1. The recipe defines the allowed transformation.
2. The transform engine applies mechanical or model-assisted changes.
3. Tests and review gates run per repository.
4. Audit records recipe version, changed files, test results, and rollback data.

Large migrations need repeatability more than creativity.

## Production Runtime Flow

Let us walk through a safe coding-agent request.

1. The user submits a goal or migration request with repository, branch, target files, and idempotency key.
2. Policy validates repository authorization, branch rules, migration allowlist, and safe paths.
3. The context loader snapshots approved files and records hashes.
4. The planner creates a structured patch or migration plan.
5. Plan policy checks changed paths, commands, diff size, destructive changes, and review requirements.
6. The patch is applied in an isolated workspace.
7. Static review scans generated changes.
8. Required tests run in a controlled environment.
9. Human review handles warnings, sensitive files, or large changes.
10. The system creates a pull request or returns a patch artifact.
11. Audit records request, context hashes, patch hash, findings, tests, reviewer, and terminal status.

The repository remains the source of truth. The agent is a contributor.

## Key Design Decision: Free-Form Generation or Recipe-Driven Migration

Option A: free-form code generation

Pros:
- Flexible for many tasks.
- Useful for small fixes and exploratory patches.
- Requires less upfront recipe work.

Cons:
- Harder to bound changes.
- Review and rollback are less predictable.
- Tests may miss semantic regressions.
- Large migrations produce inconsistent diffs.

Option B: recipe-driven migration with model assistance

Pros:
- Scope and expected changes are explicit.
- Results are easier to review across repositories.
- Rollback and reporting are clearer.
- Model assistance can handle edge cases without owning the recipe.

Cons:
- Requires recipe registry and validation.
- Less flexible for one-off tasks.
- Needs migration-specific tests.

For large-scale code migration, recipes should lead. Models can assist, but they should not define the migration boundary.

## Back-of-the-Envelope

| Item | Assumption |
| --- | --- |
| Repositories | 120 services |
| Target files per repo | 3 to 20 |
| Patch size limit | under 500 changed lines without review escalation |
| Static review target | 30 seconds per repo |
| Test budget | 10 minutes per repo before queued CI |
| Human review route | 15 percent of generated patches |
| Audit records | request, snapshot, patch, review, tests, PR |

At this scale, even a 5 percent unsafe-change rate is unacceptable. The system must deny or review aggressively.

## The Decision We Almost Got Wrong

The tempting decision was to let the model choose test commands.

It looked efficient. The model knew what it changed. The failure appeared when a security helper changed and the generated test list did not include security tests.

The non-obvious problem was that test selection is a policy decision tied to ownership and risk, not a model preference.

We changed the design by mapping changed files and risk tags to required test suites outside the model.

## Minimum Viable Version

```text
+------------------------------------------------------------+
| MINIMUM VIABLE VERSION                                     |
| Team of 4 - 8 weeks - production in 90 days               |
|                                                            |
| Build this: Repository scope policy, approved file         |
|             snapshots, patch plan schema, static review,   |
|             required tests, pull request output, audit     |
| Defer this: Fully automated multi-repo merge waves         |
|             and advanced semantic code analysis            |
| Skip this: Direct writes to protected branches             |
| Risk accepted: Most changes are review-ready patches, not  |
|             automatic merges                               |
+------------------------------------------------------------+
```

The minimum viable version protects the repository first.

## Reference Code

Start with `examples/agent-workflow/labs/07-01-ai-coding-agent/app/service.py`. Then read `examples/agent-workflow/labs/07-04-code-generation-review/app/service.py` and `examples/agent-workflow/labs/07-13-automated-code-migration/app/service.py`.

The full index of blueprints, patterns, examples, and labs for this chapter is in [source-map.md](../source-map.md) under `CH-11`.

## Wrap Up

After this chapter, the system can:

- bound repository reads and generated changes
- treat generated code as untrusted until reviewed and tested
- run code migration through recipes, tests, and pull requests
- preserve audit and rollback evidence for every patch

It still cannot:

- coordinate multiple specialized agents safely across a workflow
- decide when multi-agent coordination helps or hurts

That is the job of the next chapter.

Design principle:

The model proposes code. Repository policy, tests, owners, and audit decide whether it can land.
