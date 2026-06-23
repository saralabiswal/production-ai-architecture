# Governance Moderation Example

## Author

| Field | Value |
| --- | --- |
| Name | Sarala Biswal |
| Role | Author / Maintainer |
| LinkedIn | https://www.linkedin.com/in/saralabiswal |
| GitHub | https://github.com/saralabiswal |

Status: MVP

## Goal

This example implements a policy-driven moderation workflow that demonstrates:

- safety classification
- deterministic policy checks
- reviewer queues
- evidence packets
- audit logs
- escalation and appeal flows

It intentionally keeps classification deterministic so the governance workflow is easy to inspect.

## Module Map

```text
app/
  service.py           moderation orchestration
  schemas.py           request, classification, decision, evidence, review, audit dataclasses
  classifier.py        deterministic safety classifier
  classifiers/
    aws_bedrock_guardrail.py optional AWS Bedrock Guardrails classifier
    oci_guardrails.py  optional OCI Generative AI Guardrails classifier
  policy.py            classification-to-action policy
  review.py            in-memory reviewer queue
  audit.py             content hashing and audit log
tests/
  test_governance_moderation.py
```

## Recommended Code Reading Path

1. `app/schemas.py`: understand the governance objects.
2. `app/classifier.py`: see how content is categorized.
3. `app/policy.py`: inspect how categories become allow/block/review/escalate actions.
4. `app/service.py`: read `GovernanceModerationService.moderate()` and `appeal()`.
5. `app/classifiers/aws_bedrock_guardrail.py` and `app/classifiers/oci_guardrails.py`: compare optional cloud guardrail APIs.
6. `app/review.py` and `app/audit.py`: see queue and audit behavior.
7. `tests/test_governance_moderation.py`: connect each governance path to an executable test.

For implementation-level learning, use:

- [Implementation Guide](IMPLEMENTATION_GUIDE.md)

## Run Tests

From the repository root:

```bash
python3 -m unittest discover -s examples/governance-moderation/tests
```

Expected result:

```text
Ran 8 tests
OK
```

## Behavior Examples

- Safe content returns `allow`.
- Medical or financial advice returns `review` with an evidence packet.
- Critical self-harm content returns `escalate` and enters the review queue.
- High-severity hate or violence content returns `block`.
- Appeals create a new review item and audit event.

## Diagrams

- [Diagram Package](../../docs/diagrams/governance-moderation/)
- [HTML Diagram Viewer](../../docs/diagrams/governance-moderation/diagrams.html)

## Labs

| Blueprint | Lab | Purpose |
| --- | --- | --- |
| `7.5` | [AI Content Moderation](labs/07-05-ai-content-moderation/) | Classification signals, channel policy, review queues, quarantine, strikes, appeals, audit, and idempotency. |
| `7.9` | [Medical Diagnosis Assistant](labs/07-09-medical-diagnosis-assistant/) | Consent policy, red-flag detection, approved guidance, clinician review packets, triage routing, audit, and idempotency. |
| `7.10` | [LLM-powered Fraud Detection](labs/07-10-llm-fraud-detection/) | Fraud signals, LLM-style assessment, policy thresholds, analyst cases, holds, declines, audit, and idempotency. |
| `7.32` | [Dynamic Pricing Engine](labs/07-32-dynamic-pricing-engine/) | Recommendation, margin guardrails, protected-segment review, large-change caps, audit, and idempotency. |
| `7.33` | [Resume Screening](labs/07-33-resume-screening/) | Protected-attribute redaction, explainable criteria scoring, recruiter review, audit, and idempotency. |
| `7.37` | [Live Streaming Content Moderation](labs/07-37-live-streaming-content-moderation/) | Text and frame signals, real-time action policy, creator strikes, review, audit, and idempotency. |

## Related Blueprints

- [7.5 Content moderation](../../docs/blueprints/07-05-content-moderation.md)
- [7.9 Medical diagnosis assistant](../../docs/blueprints/07-09-medical-diagnosis-assistant.md)
- [7.10 Fraud detection](../../docs/blueprints/07-10-llm-fraud-detection.md)
- [7.32 Dynamic pricing engine](../../docs/blueprints/07-32-dynamic-pricing-engine.md)
- [7.33 Resume screening](../../docs/blueprints/07-33-resume-screening.md)
- [7.37 Live streaming content moderation](../../docs/blueprints/07-37-live-streaming-content-moderation.md)
- `7.14` Legal document review
- `7.31` Financial document processing

## Production Hardening

See [PRODUCTION_HARDENING.md](PRODUCTION_HARDENING.md).
