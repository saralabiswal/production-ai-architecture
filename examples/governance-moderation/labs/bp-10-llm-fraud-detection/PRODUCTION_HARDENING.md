# Production Hardening Notes

## Author

| Field | Value |
| --- | --- |
| Name | Sarala Biswal |
| Role | Author / Maintainer |
| LinkedIn | https://www.linkedin.com/in/saralabiswal |
| GitHub | https://github.com/saralabiswal |

This MVP demonstrates the control flow for LLM-powered fraud detection. A production system needs stronger controls around feature pipelines, model governance, decision policy, analyst workflows, side effects, privacy, audit, and feedback.

Reference code sketch: [production_reference.py](production_reference.py)

## Model and Provider Choice

- A live Ollama model is optional and mainly useful for local development or provider-integration learning.
- Production should call models through a governed model gateway where prompts, versions, data handling, retries, and audit are controlled.
- Require structured output from any LLM reviewer.
- Validate model output before policy consumes it.
- Keep deterministic hard rules outside the model.

## Fraud Signals and Features

- Add velocity signals such as many transactions per minute, many devices, or many failed challenges.
- Use account age, account history, merchant risk, device fingerprint, location, behavioral biometrics, and chargeback history.
- Version feature definitions and feature freshness.
- Keep raw sensitive payment data out of prompts.

## Decision Policy

- Policy should own approve, challenge, hold, and decline actions.
- Use thresholds by tenant, channel, product, region, merchant type, and customer segment.
- Keep hard-rule overrides explainable and auditable.
- Add rollback controls for threshold changes.

## Analyst Workflow

- Create compact case packets with signals, LLM summary, source evidence, and reason codes.
- Support analyst resolution outcomes such as confirmed fraud, false positive, customer verified, and needs more information.
- Feed outcomes back into evaluation and threshold tuning.

## Side Effects

- Step-up challenges, holds, declines, and notifications must be idempotent.
- High-risk actions should be traceable and reversible where business policy allows.
- Avoid duplicate customer challenges during retries.

## Privacy and Security

- Tokenize or redact payment identifiers.
- Minimize prompt content sent to model providers.
- Enforce tenant and account boundaries.
- Encrypt audit and case evidence.
- Separate analyst access roles from engineering access roles.

## Observability

- Track approve, challenge, hold, decline, and false-positive rates.
- Track model latency, schema validation failures, retry rate, and provider fallback.
- Track analyst queue age, case resolution rate, confirmed fraud rate, and chargeback outcomes.
- Alert on sudden threshold drift or model-output anomalies.
