# Medical Diagnosis Assistant Lab

## Author

| Field | Value |
| --- | --- |
| Name | Sarala Biswal |
| Role | Author / Maintainer |
| LinkedIn | https://www.linkedin.com/in/saralabiswal |
| GitHub | https://github.com/saralabiswal |

Status: MVP

This lab implements a small, dependency-light governance workflow for blueprint `BP-09`.

Important framing: this lab models clinical decision support and triage. It does not produce autonomous diagnoses or treatment plans. The service gathers intake, detects red flags, retrieves approved guidance, routes work to clinician review, and audits the decision.

## What It Demonstrates

- consent and request policy before clinical processing
- non-diagnostic clinical signal extraction
- red-flag detection
- approved guidance retrieval
- triage policy for emergency and clinician-review routing
- clinician review packets
- audit events for denied, review, urgent, and emergency outcomes
- idempotent replay before duplicate review packets or audit writes

## Module Map

```text
app/
  service.py         medical-assistant orchestration and safety gates
  schemas.py         patient, intake, signal, guidance, decision, response dataclasses
  intake_policy.py   consent and request validation
  signals.py         deterministic non-diagnostic signal extraction
  guidance.py        approved guidance retrieval
  triage_policy.py   emergency and clinician-review routing policy
  review.py          in-memory clinician review queue
  audit.py           in-memory terminal audit events
tests/
  test_medical_diagnosis_assistant.py
```

## Recommended Code Reading Path

1. `tests/test_medical_diagnosis_assistant.py`: see the expected governance scenarios.
2. `app/schemas.py`: understand patient, intake, signals, guidance, decisions, and responses.
3. `app/service.py`: read `MedicalDiagnosisAssistantService.assess()` from top to bottom.
4. `app/intake_policy.py`: inspect consent and request validation.
5. `app/signals.py`: see deterministic red-flag and category signal extraction.
6. `app/guidance.py`: see approved guidance retrieval.
7. `app/triage_policy.py`: see emergency and clinician-review routing.
8. `app/review.py`: see clinician review packet creation.
9. `app/audit.py`: see terminal decision evidence.

For implementation-level learning, use:

- [Implementation Guide](IMPLEMENTATION_GUIDE.md)
- [Code Calling Sequence](../../../../docs/diagrams/medical-diagnosis-assistant/code-calling-sequence.md)
- [HTML Diagram Viewer](../../../../docs/diagrams/medical-diagnosis-assistant/diagrams.html)

## Run Tests

From the repository root:

```bash
python3 -m unittest discover -s examples/governance-moderation/labs/bp-09-medical-diagnosis-assistant/tests
```

Expected result:

```text
Ran 7 tests
OK
```

## Behavior Examples

Red flags:

- chest pain or shortness of breath produces `emergency_referral`
- review packet is created
- no diagnosis text is produced

Common symptoms:

- respiratory symptoms produce `clinician_review`
- approved guidance is cited
- intake summary is prepared for clinician review

High severity:

- severity `8` or above produces `urgent_clinician_review`

Pediatric request:

- patient age under 13 routes to clinician review

Consent failure:

- missing `clinical_assist` consent returns `policy_denied`
- no review packet is created

Idempotent replay:

- repeated idempotency key returns the stored response
- review packet and audit event are not duplicated

## Related Blueprint and Pattern

- [BP-09 Medical Diagnosis Assistant](../../../../docs/blueprints/bp-09-medical-diagnosis-assistant.md)
- [Governance Moderation Example](../../)
- [Diagram Package](../../../../docs/diagrams/medical-diagnosis-assistant/)

## Production Hardening

See [PRODUCTION_HARDENING.md](PRODUCTION_HARDENING.md).
