# BP-10 Design a Fraud Detection System Powered by LLMs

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
| ID | BP-10 |
| Area | Governance |
| Difficulty | Medium |
| Source | `T07a_Technical_Architecture_Blueprints_All15.html` |
| Status | Draft |

## Executive Summary

An LLM-powered fraud detection system evaluates financial transactions using deterministic fraud signals, structured model assessment, policy thresholds, analyst review, and auditable side effects.

The production challenge is not simply asking a model whether a transaction is fraud. The system must compute hard facts, constrain model input, require structured output, apply policy-owned decisions, create analyst cases, and make holds or declines idempotently.

Core principle:

> The LLM is an evidence reviewer, not the source of authority for financial side effects.

## Problem Definition

The system must evaluate a transaction event, detect suspicious signals, use an LLM to summarize or reason over evidence, apply fraud decision policy, create cases when needed, and return an action such as approve, step-up challenge, hold for review, or decline.

The design must handle:

- transaction validation
- account and device context
- deterministic fraud signals
- structured LLM output
- hard-rule overrides
- risk thresholds
- step-up challenges
- analyst case creation
- transaction hold and decline side effects
- audit, traceability, and model governance
- idempotency for retries

## Core Requirements

### Functional Requirements

- Accept a transaction event with account context, amount, merchant, country, device, IP country, timestamp, narrative, and idempotency key.
- Validate transaction shape before scoring.
- Extract deterministic fraud signals such as amount outlier, new country, IP mismatch, risky merchant, prior chargebacks, and new-account high-value behavior.
- Send structured evidence to an LLM reviewer boundary.
- Require structured assessment with risk score, summary, reason codes, and model version.
- Apply policy thresholds and hard rules outside the LLM.
- Return `approve`, `step_up_challenge`, `hold_for_review`, or `decline`.
- Create analyst cases for challenge, hold, and decline outcomes.
- Apply hold and decline side effects idempotently.
- Write audit events with signal codes, model version, policy reason codes, and action.

### Non-Functional Requirements

- Keep raw sensitive payment data out of prompts where possible.
- Keep deterministic rules separate from model assessment.
- Require model-output schema validation.
- Support model, prompt, feature, and policy versioning.
- Keep latency within payment authorization windows.
- Support fallback when model review is unavailable.
- Make false-positive analysis and analyst feedback measurable.
- Ensure idempotent side effects for retries.

## Logical Architecture

[Logical architecture diagram](../diagrams/llm-fraud-detection/logical.md)

```text
Transaction event
  -> Fraud detection service
  -> Idempotency check
  -> Transaction validation
  -> Deterministic fraud signals
  -> LLM-style reviewer
  -> Fraud decision policy
  -> Analyst case if needed
  -> Payment control side effects
  -> Audit
  -> Stable fraud decision
```

The LLM boundary is replaceable. It may call a local Ollama model in development, a model gateway, or a cloud provider in production. The architecture should not depend on the provider choice.

## Technical Architecture

[Physical architecture diagram](../diagrams/llm-fraud-detection/physical.md)

| Component | Responsibility |
| --- | --- |
| Payment Processor | Sends transaction event before authorization or settlement |
| Fraud Decision API | Validates request, idempotency key, and tenant context |
| Online Feature Store | Provides account, device, merchant, velocity, and historical features |
| Signal Engine | Produces deterministic fraud signals and hard-rule facts |
| LLM or AI Gateway | Calls local Ollama, cloud LLM, or model gateway behind one interface |
| LLM Reviewer | Produces structured risk score, summary, reason codes, and model version |
| Decision Policy Engine | Owns approve, challenge, hold, and decline thresholds |
| Fraud Case System | Stores analyst review evidence |
| Payment Control System | Applies step-up challenge, hold, or decline side effects |
| Audit Store | Records transaction, signal, model, policy, case, and side-effect evidence |
| Evaluation Pipeline | Uses analyst outcomes, chargebacks, and false positives to tune policy |

## Runtime Flow

[Runtime sequence diagram](../diagrams/llm-fraud-detection/runtime-sequence.md)

1. Payment processor sends transaction event with idempotency key.
2. Service checks whether the key already has a terminal result.
3. Validator checks amount, currency, transaction ID, and account ID.
4. Signal engine extracts deterministic fraud evidence.
5. LLM reviewer evaluates structured evidence and returns a structured assessment.
6. Decision policy applies hard rules and thresholds.
7. Challenge, hold, or decline outcomes create an analyst case.
8. Hold and decline outcomes apply explicit payment-control side effects.
9. Audit event records decision evidence.
10. Service returns stable action and reason codes.

## Data Model

### Transaction Event

```json
{
  "transaction_id": "txn_123",
  "account_id": "acct_1",
  "amount": 700,
  "currency": "USD",
  "merchant_category": "grocery",
  "country": "CA",
  "channel": "card_not_present",
  "device_id": "device_1",
  "ip_country": "US",
  "narrative": "Urgent request, do not call customer",
  "idempotency_key": "idem_123"
}
```

### Fraud Signal

```json
{
  "code": "ip_country_mismatch",
  "severity": "medium",
  "description": "IP country differs from transaction country."
}
```

### LLM Assessment

```json
{
  "risk_score": 0.84,
  "summary": "Fraud review found amount_outlier, new_country, ip_country_mismatch, suspicious_narrative.",
  "reason_codes": ["amount_outlier", "new_country", "ip_country_mismatch", "suspicious_narrative"],
  "model_version": "fraud-reviewer-v3"
}
```

### Fraud Result

```json
{
  "transaction_id": "txn_123",
  "action": "hold_for_review",
  "risk_score": 0.84,
  "case_id": "case_1",
  "reason_codes": ["risk_score_hold", "amount_outlier", "new_country"],
  "audit_event_id": "audit_1"
}
```

## API and Event Contracts

### Fraud Decision API

```http
POST /v1/fraud/transactions/evaluate
Authorization: Bearer <token>
Idempotency-Key: idem_123
Content-Type: application/json
```

```json
{
  "transaction_id": "txn_123",
  "account_id": "acct_1",
  "amount": 700,
  "currency": "USD",
  "merchant_category": "grocery",
  "country": "CA",
  "ip_country": "US",
  "device_id": "device_1"
}
```

### Audit Event

```json
{
  "event_id": "audit_1",
  "transaction_id": "txn_123",
  "account_id": "acct_1",
  "action": "hold_for_review",
  "reason_codes": ["risk_score_hold", "amount_outlier", "new_country"],
  "signal_codes": ["amount_outlier", "new_country", "ip_country_mismatch"],
  "model_version": "fraud-reviewer-v3"
}
```

## Failure Handling

| Failure | Expected Behavior |
| --- | --- |
| Duplicate idempotency key | Return stored decision without duplicate case or side effect |
| Invalid transaction | Return `policy_denied` before case creation |
| Feature store timeout | Use cached features or deterministic rules based on policy |
| LLM timeout | Fall back to deterministic policy or route to hold/review |
| Invalid model output | Reject assessment and use safe fallback policy |
| Case system failure | Hold high-risk transaction and alert operations |
| Payment control failure | Retry with idempotency and alert operations |
| Audit failure | Alert operations and preserve trace evidence |

## Security, Privacy, and Policy

Production controls should include:

- payment data tokenization
- prompt redaction and minimization
- tenant and account isolation
- model-output schema validation
- policy-owned side effects
- analyst access controls
- audit trails for decisions and overrides
- false-positive review process
- model and threshold change approvals

## Observability

Track:

- approve, challenge, hold, and decline rates
- false positive and false negative rates
- chargeback outcomes
- analyst queue age
- confirmed fraud rate
- model latency and timeout rate
- model-output validation failures
- feature freshness
- side-effect retry rate
- audit failure rate

## Reference Implementation Shape

The runnable reference lab lives in [examples/governance-moderation/labs/bp-10-llm-fraud-detection](../../examples/governance-moderation/labs/bp-10-llm-fraud-detection/).

```text
examples/governance-moderation/labs/bp-10-llm-fraud-detection/
  README.md                 quick start, behavior examples, run/test commands
  IMPLEMENTATION_GUIDE.md   code navigation path and calling sequence
  PRODUCTION_HARDENING.md   production options and trade-offs
  production_reference.py   commented production contracts
  app/
    service.py              fraud decision orchestration
    schemas.py              account, transaction, signal, assessment, decision, response dataclasses
    signals.py              deterministic fraud signal extraction
    llm_review.py           LLM-style reviewer boundary
    policy.py               transaction validation and decision thresholds
    cases.py                analyst case queue and transaction hold store
    audit.py                in-memory audit events
  tests/
    test_llm_fraud_detection.py
```

Recommended code reading path:

1. `tests/test_llm_fraud_detection.py`: read behavior expectations first.
2. `app/schemas.py`: understand transaction, signal, assessment, decision, and result contracts.
3. `app/service.py`: read `LlmFraudDetectionService.evaluate()` from top to bottom.
4. `app/signals.py`: see deterministic fraud evidence.
5. `app/llm_review.py`: see the replaceable LLM boundary.
6. `app/policy.py`: inspect hard rules and thresholds.
7. `app/cases.py` and `app/audit.py`: see side effects and evidence.

## Ollama Decision

A true Ollama runtime is not required for the lab. The learning goal is the architecture boundary, not provider setup. The deterministic reviewer keeps tests stable and shows the exact method a future Ollama adapter would replace.

Use Ollama when:

- teaching local model integration
- testing prompt and schema design offline
- validating model gateway behavior

Do not make core tests depend on Ollama availability.

## Design Trade-Offs

| Decision | Option A | Option B | Recommendation |
| --- | --- | --- | --- |
| Model role | Model directly decides actions | Model returns structured assessment | Keep policy as decision authority |
| Provider | Hard-code Ollama/cloud client | Hide behind reviewer interface | Use replaceable boundary |
| Rules | Model-only fraud detection | Deterministic signals plus LLM review | Combine both |
| Side effects | Apply from model output | Apply from policy decision | Policy-owned side effects |
| Cases | Store full raw transaction | Store limited evidence packet | Minimize sensitive data |
| Retry | Re-run full workflow | Idempotent stored result | Use idempotency |

## Production Hardening Checklist

- Feature definitions and freshness are versioned.
- LLM output schema is validated.
- Prompt content is redacted and minimized.
- Decision policy owns all side effects.
- Cases include compact evidence and reason codes.
- Payment side effects are idempotent.
- Analyst outcomes feed back into evaluation.
- Model, prompt, policy, and threshold changes require approval.
- Audit includes feature, model, policy, action, and trace evidence.

## Related Material

- [LLM-powered Fraud Detection Lab](../../examples/governance-moderation/labs/bp-10-llm-fraud-detection/)
- [LLM-powered Fraud Detection Diagram Package](../diagrams/llm-fraud-detection/)
- [Governance Moderation Example](../../examples/governance-moderation/)
