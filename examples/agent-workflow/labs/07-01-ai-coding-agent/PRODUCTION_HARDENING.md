# Production Hardening Notes

## Author

| Field | Value |
| --- | --- |
| Name | Sarala Biswal |
| Role | Author / Maintainer |
| LinkedIn | https://www.linkedin.com/in/saralabiswal |
| GitHub | https://github.com/saralabiswal |

This MVP demonstrates the control flow for an AI coding agent. A production implementation needs stronger controls around workspace isolation, source control, review, patch safety, test execution, secrets, and audit.

Reference code sketch: [production_reference.py](production_reference.py)

## Workspace Isolation

- Run every task in an isolated workspace or container.
- Use short-lived credentials scoped to one repository and branch.
- Block secret-bearing files before context loading.
- Enforce maximum files, maximum diff size, and maximum runtime.
- Treat generated commands as untrusted until policy approves them.

Best production option: clone or mount a repository into an ephemeral sandbox, apply patches there, run tests there, and publish only approved diffs.

## Source Control

- Create a branch per task.
- Commit only machine-generated changes that passed policy and tests.
- Open a pull request instead of pushing directly to protected branches.
- Include patch summary, tests run, risk flags, model route, prompt version, and trace ID in pull-request metadata.

## Policy

- Evaluate policy before reading files and again before applying patches.
- Separate request policy, file-scope policy, command policy, patch policy, and merge policy.
- Require review for destructive changes, security-sensitive paths, dependency changes, database migrations, authentication code, and production deployment files.
- Deny unbounded repository search unless policy explicitly allows it.

## Test Execution

- Run static checks before unit tests.
- Run tests in a sandbox with network disabled unless explicitly approved.
- Capture command, exit code, duration, stdout/stderr hashes, and changed file list.
- Do not commit or open an auto-merge pull request when checks fail.

## Secrets and Data Protection

- Use secret scanning before and after patch generation.
- Do not send secret-bearing files to model context.
- Redact logs and traces.
- Preserve tenant and repository boundaries in every audit record.

## Human Review

- Route high-risk changes to code owners.
- Require explicit approval before merge or deployment.
- Show reviewers the goal, file context summary, diff, tests, policy decisions, and model route.
- Keep reviewer decisions in the audit trail.

## Evaluation

- Maintain golden coding tasks with expected diffs and tests.
- Track patch correctness, review rejection rate, test failure rate, rollback rate, latency, and cost.
- Evaluate by task type: bug fix, documentation, refactor, migration, test generation, and security fix.
- Block model or policy changes that increase unsafe diff rate.

## Operations

- Monitor sandbox failure rate, test duration, policy-denial rate, review backlog, and merge failure rate.
- Alert on secret exposure, unexpected file scope expansion, failing audit writes, and direct protected-branch writes.
- Keep every generated patch traceable to request ID, user, repository, branch, model route, policy version, and test run.
