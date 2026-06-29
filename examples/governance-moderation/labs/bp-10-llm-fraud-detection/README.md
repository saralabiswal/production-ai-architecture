# LLM-powered Fraud Detection Lab

## Author

| Field | Value |
| --- | --- |
| Name | Sarala Biswal |
| Role | Author / Maintainer |
| LinkedIn | https://www.linkedin.com/in/saralabiswal |
| GitHub | https://github.com/saralabiswal |

Status: MVP

This lab implements a small, dependency-light fraud detection workflow for blueprint `BP-10`.

It is intentionally not a direct Ollama or cloud model integration. The lab uses a deterministic LLM-style reviewer so engineers can learn the architecture without running a model server. In production, the same reviewer boundary can call Ollama for local development, an AI gateway, or a governed cloud model.

## What It Demonstrates

- transaction validation before scoring
- deterministic fraud signal extraction
- LLM-style fraud assessment with structured output
- policy-owned approve, challenge, hold, and decline decisions
- hard-rule override for risky merchant and amount combinations
- analyst case creation
- transaction hold and decline side effects
- audit events with signal codes and model version
- idempotent replay before duplicate cases, holds, declines, or audit writes

## Module Map

```text
app/
  service.py       fraud detection orchestration and control gates
  schemas.py       account, transaction, signal, assessment, decision, case, audit dataclasses
  signals.py       deterministic fraud signal extraction
  llm_review.py    deterministic LLM-style reviewer boundary
  policy.py        request validation and fraud decision policy
  cases.py         analyst case queue and transaction hold store
  audit.py         in-memory terminal fraud audit events
tests/
  test_llm_fraud_detection.py
```

## Recommended Code Reading Path

1. `tests/test_llm_fraud_detection.py`: see the expected fraud scenarios.
2. `app/schemas.py`: understand account, transaction, signal, assessment, decision, and response objects.
3. `app/service.py`: read `LlmFraudDetectionService.evaluate()` from top to bottom.
4. `app/policy.py`: inspect transaction validation and decision thresholds.
5. `app/signals.py`: see deterministic fraud signal extraction.
6. `app/llm_review.py`: see the replaceable LLM reviewer boundary.
7. `app/cases.py`: see analyst case and transaction hold side effects.
8. `app/audit.py`: see terminal decision evidence.

For implementation-level learning, use:

- [Implementation Guide](IMPLEMENTATION_GUIDE.md)
- [Code Calling Sequence](../../../../docs/diagrams/llm-fraud-detection/code-calling-sequence.md)
- [HTML Diagram Viewer](../../../../docs/diagrams/llm-fraud-detection/diagrams.html)

## Run Tests

From the repository root:

```bash
python3 -m unittest discover -s examples/governance-moderation/labs/bp-10-llm-fraud-detection/tests
```

Expected result:

```text
Ran 7 tests
OK
```

## Behavior Examples

Low risk:

- no fraud signals
- action is `approve`
- no case is created

Step-up challenge:

- amount outlier plus new country
- action is `step_up_challenge`
- analyst case is created

Hold for review:

- multiple risk signals and suspicious narrative
- action is `hold_for_review`
- transaction ID is held

Decline:

- hard-rule combination of risky merchant category and amount outlier
- action is `decline`
- transaction ID is recorded as declined

Invalid transaction:

- invalid amount returns `policy_denied`
- no case is created

Idempotent replay:

- repeated idempotency key returns the stored response
- case, hold, decline, and audit side effects are not duplicated

## Do We Need Ollama?

No for this lab. A live Ollama model would make tests slower, environment-dependent, and harder for beginners to run.

Use a true Ollama integration only when the learning goal is provider integration. Here the learning goal is fraud architecture: deterministic signals, LLM review boundary, policy thresholds, case routing, side effects, audit, and idempotency.

## Related Blueprint and Pattern

- [BP-10 LLM-powered Fraud Detection](../../../../docs/blueprints/bp-10-llm-fraud-detection.md)
- [Governance Moderation Example](../../)
- [Diagram Package](../../../../docs/diagrams/llm-fraud-detection/)

## Production Hardening

See [PRODUCTION_HARDENING.md](PRODUCTION_HARDENING.md).
