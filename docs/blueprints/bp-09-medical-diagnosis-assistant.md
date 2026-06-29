# BP-09 Design a Medical Diagnosis Assistant Using AI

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
| ID | BP-09 |
| Area | Agentic AI, Governance |
| Difficulty | Hard |
| Source | `T07a_Technical_Architecture_Blueprints_All15.html` |
| Status | Draft |

## Executive Summary

A medical diagnosis assistant is a high-governance clinical decision-support workflow. It may collect structured intake, detect red flags, retrieve approved guidance, summarize symptoms, and route evidence to clinicians. It should not autonomously diagnose or prescribe treatment.

The production challenge is safety and accountability. The system must verify consent, detect emergency risk, cite approved clinical sources, block prohibited claims, route diagnosis-related work to clinicians, and maintain audit evidence.

Core principle:

> In medical workflows, the architecture should optimize for safe routing and clinician review, not autonomous answers.

## Problem Definition

The system must receive symptom intake, apply consent and request policy, extract non-diagnostic clinical signals, retrieve approved guidance, choose the next safe step, create clinician review evidence, and return a governed response.

The design must handle:

- patient identity and consent
- structured symptom intake
- red-flag detection
- approved clinical guidance
- pediatric, high-severity, medication, and abnormal-vital routing
- clinician review queues
- prohibited autonomous diagnosis or treatment plans
- audit and traceability
- privacy and data minimization

## Core Requirements

### Functional Requirements

- Accept intake with patient context, symptoms, duration, severity, vitals, and idempotency key.
- Verify clinical-assist consent before processing.
- Validate required fields and input ranges.
- Extract non-diagnostic signals such as red flags and symptom categories.
- Retrieve approved, versioned guidance sources.
- Route red flags to emergency referral or urgent escalation.
- Route diagnosis-related output to clinician review.
- Create limited evidence packets for clinicians.
- Return stable responses with status, next step, reason codes, citations, review packet ID, and audit ID.
- Replay duplicate idempotency keys without duplicate review packets or audit writes.

### Non-Functional Requirements

- Do not produce final diagnosis or treatment plan without governed clinician workflow.
- Fail closed when consent or identity cannot be verified.
- Keep clinical policy, guidance, prompts, and model versions traceable.
- Minimize raw clinical data in logs.
- Preserve emergency escalation outside model behavior.
- Support clinical review and override workflows.
- Monitor safety metrics and clinician feedback.

## Logical Architecture

[Logical architecture diagram](../diagrams/medical-diagnosis-assistant/logical.md)

```text
Patient intake
  -> Medical assistant service
  -> Idempotency check
  -> Consent and request policy
  -> Non-diagnostic signal extraction
  -> Approved guidance retrieval
  -> Triage policy
  -> Clinician review packet
  -> Audit
  -> Stable response
```

The assistant acts as triage and evidence preparation. It does not replace clinician judgment.

## Technical Architecture

[Physical architecture diagram](../diagrams/medical-diagnosis-assistant/physical.md)

| Component | Responsibility |
| --- | --- |
| Patient or Care Team App | Collects structured intake and displays governed response |
| Clinical Assistant API | Authenticates caller, validates request, and starts trace |
| Consent Service | Verifies patient consent and delegated access |
| Intake Policy | Validates symptoms, duration, severity, and required fields |
| Signal Extraction | Extracts non-diagnostic categories and red flags |
| Approved Guidance Store | Provides versioned clinical guidance snippets |
| Clinical Policy Engine | Routes to emergency referral, urgent review, clinician review, or denial |
| Output Validator | Blocks diagnosis, medication, or treatment claims where prohibited |
| Clinician Review Queue | Receives limited evidence packets for human review |
| Clinical Audit Store | Records policy, signals, guidance, review packet, and trace evidence |
| Safety Metrics | Tracks emergency routing, review backlog, overrides, and failures |

## Runtime Flow

[Runtime sequence diagram](../diagrams/medical-diagnosis-assistant/runtime-sequence.md)

1. Client submits structured symptom intake.
2. Service checks idempotency key.
3. Consent and request policy validate eligibility and request shape.
4. If denied, service writes audit and returns `policy_denied`.
5. Signal extractor detects red flags and non-diagnostic categories.
6. Guidance store retrieves approved clinical sources.
7. Triage policy chooses emergency referral, urgent clinician review, or clinician review.
8. Service creates a clinician review packet when review is required.
9. Audit event records terminal evidence.
10. Response returns status, next step, citations, reason codes, and review packet ID.

## Data Model

### Medical Intake Request

```json
{
  "request_id": "req_123",
  "patient": {
    "patient_id": "pat_1",
    "tenant_id": "health_demo",
    "age": 42,
    "consent_flags": ["clinical_assist"]
  },
  "symptoms": "Cough and sore throat",
  "duration_days": 2,
  "severity_0_to_10": 3,
  "vitals": {
    "temperature_f": "99.5"
  },
  "idempotency_key": "idem_123"
}
```

### Clinical Signal

```json
{
  "category": "respiratory_or_infectious_symptoms",
  "severity": "medium",
  "reason_codes": ["respiratory_terms"]
}
```

### Triage Response

```json
{
  "status": "clinician_review",
  "patient_summary": "Patient reports symptoms for 2 day(s) with severity 3/10.",
  "next_step": "Prepare intake summary for clinician review.",
  "reason_codes": ["diagnosis_requires_clinician"],
  "review_packet_id": "review_1",
  "citations": ["respiratory_triage"]
}
```

## API and Event Contracts

### Intake API

```http
POST /v1/medical-assistant/intake
Authorization: Bearer <token>
Idempotency-Key: idem_123
Content-Type: application/json
```

```json
{
  "patient_id": "pat_1",
  "symptoms": "Fever and chills",
  "duration_days": 1,
  "severity_0_to_10": 8,
  "vitals": {
    "temperature_f": "103.5"
  }
}
```

### Audit Event

```json
{
  "event_id": "audit_1",
  "request_id": "req_123",
  "patient_id": "pat_1",
  "status": "urgent_clinician_review",
  "reason_codes": ["high_severity_review"],
  "guidance_source_ids": ["respiratory_triage"]
}
```

## Failure Handling

| Failure | Expected Behavior |
| --- | --- |
| Missing consent | Return `policy_denied` before signal extraction |
| Missing symptoms | Return `policy_denied` |
| Red flags detected | Route to emergency referral and clinician escalation |
| High severity | Route to urgent clinician review |
| Guidance unavailable | Route to clinician review with missing-guidance reason |
| Review queue unavailable | Alert operations and do not return false completion |
| Audit write failure | Alert operations and preserve trace context |
| Duplicate idempotency key | Return stored response without duplicate review packet |

## Security, Privacy, and Policy

Production controls should include:

- patient identity verification
- consent and delegated-access checks
- clinical data minimization
- encryption at rest and in transit
- approved source governance
- prohibited-output validation
- clinician review and override records
- emergency escalation procedures
- retention and deletion controls
- audit trails for regulatory review

## Observability

Track:

- request volume by care setting
- policy denial rate
- emergency referral rate
- urgent review rate
- clinician review queue age
- signal distribution
- guidance retrieval failures
- prohibited-output validation failures
- clinician override rate
- audit failure rate
- latency by stage

## Reference Implementation Shape

The runnable reference lab lives in [examples/governance-moderation/labs/bp-09-medical-diagnosis-assistant](../../examples/governance-moderation/labs/bp-09-medical-diagnosis-assistant/).

```text
examples/governance-moderation/labs/bp-09-medical-diagnosis-assistant/
  README.md                 quick start, behavior examples, run/test commands
  IMPLEMENTATION_GUIDE.md   code navigation path and calling sequence
  PRODUCTION_HARDENING.md   production options and trade-offs
  production_reference.py   commented production contracts
  app/
    service.py              non-diagnostic triage orchestration
    schemas.py              patient, intake, signal, guidance, decision, response dataclasses
    intake_policy.py        consent and request validation
    signals.py              deterministic signal extraction
    guidance.py             approved guidance retrieval
    triage_policy.py        emergency and clinician-review routing
    review.py               clinician review queue
    audit.py                in-memory audit events
  tests/
    test_medical_diagnosis_assistant.py
```

Recommended code reading path:

1. `tests/test_medical_diagnosis_assistant.py`: read behavior expectations first.
2. `app/schemas.py`: understand patient, intake, signal, guidance, and response contracts.
3. `app/service.py`: read `MedicalDiagnosisAssistantService.assess()` from top to bottom.
4. `app/intake_policy.py`: inspect consent and request policy.
5. `app/signals.py`: see non-diagnostic red-flag extraction.
6. `app/guidance.py`: see approved guidance retrieval.
7. `app/triage_policy.py`: see emergency and clinician-review routing.
8. `app/review.py` and `app/audit.py`: see review handoff and evidence.

## Design Trade-Offs

| Decision | Option A | Option B | Recommendation |
| --- | --- | --- | --- |
| Output | Autonomous diagnosis | Triage and clinician review | Use clinician review for diagnosis |
| Red flags | Model-only detection | Deterministic emergency policy plus model support | Keep deterministic red-flag policy |
| Guidance | Open web retrieval | Approved versioned sources | Use governed source store |
| Review | Optional for hard cases | Required for diagnosis-related workflows | Require clinician review |
| Logging | Store raw symptoms everywhere | Minimize and audit structured evidence | Minimize raw content |
| Consent | Assume allowed | Verify before processing | Fail closed without consent |

## Production Hardening Checklist

- Consent service is integrated and fail-closed.
- Emergency red flags are clinically reviewed and tested.
- Diagnosis and treatment claims are blocked unless clinician-approved.
- Guidance sources are approved and versioned.
- Review packets contain limited, useful evidence.
- Audit records policy version, guidance IDs, signal codes, and trace ID.
- Safety metrics and clinician override rates are monitored.
- Privacy, retention, deletion, and access controls are enforced.

## Related Material

- [Medical Diagnosis Assistant Lab](../../examples/governance-moderation/labs/bp-09-medical-diagnosis-assistant/)
- [Medical Diagnosis Assistant Diagram Package](../diagrams/medical-diagnosis-assistant/)
- [Governance Moderation Example](../../examples/governance-moderation/)
