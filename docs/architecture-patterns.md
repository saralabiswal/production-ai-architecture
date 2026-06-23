# Core Architecture Patterns

## Author

| Field | Value |
| --- | --- |
| Name | Sarala Biswal |
| Role | Author / Maintainer |
| LinkedIn | https://www.linkedin.com/in/saralabiswal |
| GitHub | https://github.com/saralabiswal |

Across the 37 blueprints, the same production architecture pattern appears repeatedly.

```text
Request
-> API Gateway
-> Authentication, authorization, tenant boundary
-> Policy, rate, budget, and risk checks
-> Context, retrieval, memory, and state
-> Orchestrator or workflow engine
-> Model gateway and tool executor
-> Validation, guardrails, and human review
-> Audit, traces, metrics, evaluation, and feedback
-> Response, action, degraded result, or escalation
```

## Key Principles

1. AI is not the source of truth for permissions, policy, state, or irreversible actions.
2. Deterministic controls should own validation, authorization, retries, idempotency, and audit.
3. Every model call should have routing, timeout, cost, and structured-output controls.
4. Retrieval should preserve source identity, freshness, permission boundaries, and citation lineage.
5. Human review should be explicit for high-impact, low-confidence, regulated, or irreversible outcomes.
6. Evaluation is a production system, not a one-time benchmark.
7. Degraded behavior should be designed, not accidental.

## Common Components

| Component | Responsibility |
| --- | --- |
| API Gateway | Authentication, rate limiting, request shaping, idempotency |
| Policy Engine | Permissions, risk tiering, data classification, review routing |
| Context Service | Retrieval, memory loading, source freshness, permission filtering |
| Orchestrator | Workflow state, task decomposition, checkpointing, tool sequencing |
| Model Gateway | Provider routing, prompt versions, structured output, token accounting |
| Tool Executor | Sandboxed tool execution, retries, timeouts, side-effect control |
| Validation Layer | Schema validation, citation checks, safety checks, confidence thresholds |
| Review Queue | Human-in-the-loop decisions for sensitive or uncertain workflows |
| Audit Log | Immutable record of decisions, hashes, model routes, policy versions |
| Evaluation System | Golden sets, regression gates, LLM-judge calibration, telemetry review |
| Observability Stack | Traces, logs, metrics, alerts, SLOs, cost attribution |

