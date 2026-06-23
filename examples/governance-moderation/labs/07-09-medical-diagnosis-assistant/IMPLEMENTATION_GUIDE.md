# Medical Diagnosis Assistant Implementation Guide

## Author

| Field | Value |
| --- | --- |
| Name | Sarala Biswal |
| Role | Author / Maintainer |
| LinkedIn | https://www.linkedin.com/in/saralabiswal |
| GitHub | https://github.com/saralabiswal |

This guide explains how to navigate the Medical Diagnosis Assistant lab as an implementation, not just as a runnable demo.

Use it with:

- [README.md](README.md) for quick start and behavior examples
- [Code Calling Sequence](../../../../docs/diagrams/medical-diagnosis-assistant/code-calling-sequence.md) for the numbered runtime flow
- [MedicalDiagnosisAssistantService.assess()](app/service.py) as the main code path
- [test_medical_diagnosis_assistant.py](tests/test_medical_diagnosis_assistant.py) as executable proof of behavior

## Mental Model

This architecture is a governed clinical triage workflow.

The assistant does not diagnose. It validates consent, summarizes intake, detects red flags, retrieves approved guidance, chooses safe routing, creates clinician review evidence, and writes audit records.

Main idea:

```text
Medical intake
  -> idempotency check
  -> consent and request policy
  -> non-diagnostic signal extraction
  -> approved guidance retrieval
  -> triage policy
  -> clinician review packet
  -> audit
  -> stable response
```

## File Roles

| File | Role | Read When |
| --- | --- | --- |
| [tests/test_medical_diagnosis_assistant.py](tests/test_medical_diagnosis_assistant.py) | Executable safety scenarios | You want the fastest behavior overview. |
| [app/schemas.py](app/schemas.py) | Patient, intake, signal, guidance, decision, response, and audit contracts | You want the data shapes. |
| [app/service.py](app/service.py) | Main orchestrator | You want the architecture in executable form. |
| [app/intake_policy.py](app/intake_policy.py) | Consent and request policy | You want the first safety gate. |
| [app/signals.py](app/signals.py) | Non-diagnostic signal extraction | You want red-flag behavior. |
| [app/guidance.py](app/guidance.py) | Approved guidance retrieval | You want controlled knowledge inputs. |
| [app/triage_policy.py](app/triage_policy.py) | Emergency and review routing | You want the decision policy. |
| [app/review.py](app/review.py) | Clinician review queue | You want human review handoff. |
| [app/audit.py](app/audit.py) | Terminal audit trail | You want evidence records. |

## Step-by-Step Code Walkthrough

| Step | Code to Read | What to Look For | Why It Matters |
| --- | --- | --- | --- |
| 01 | `PatientContext(...)` in tests | Builds age and consent context. | Medical workflows need explicit patient and consent context. |
| 02 | `MedicalIntakeRequest(...)` | Builds symptoms, duration, severity, vitals, and idempotency key. | Intake is structured before processing. |
| 03 | `assess()` | Main method; read top to bottom. | This is the governed workflow. |
| 04 | `evaluate_intake()` | Blocks missing consent and invalid input. | Policy runs before clinical processing. |
| 05 | `extract()` | Returns red-flag and category signals. | Signals are not diagnoses. |
| 06 | `retrieve()` | Loads approved guidance. | Guidance is controlled and citable. |
| 07 | `decide()` | Chooses emergency or clinician-review routing. | Policy owns the next safe step. |
| 08 | `_review_packet()` | Builds limited evidence for clinicians. | Humans receive structured evidence. |
| 09 | `audit.write()` | Records terminal evidence. | Medical workflows require traceability. |

## Main Method

Read [MedicalDiagnosisAssistantService.assess()](app/service.py) in one sitting.

It has four control gates:

1. **Idempotency gate**: repeated keys return stored results.
2. **Consent/request gate**: missing consent or malformed intake stops early.
3. **Triage policy gate**: signals route to emergency or clinician review.
4. **Audit gate**: every terminal response is recorded.

## Learning Exercises

1. Add clinician resolution outcomes to review packets.
2. Add age-specific policy rules for older adults.
3. Add structured medication and allergy checks that route to clinician review.
4. Add source versioning for approved guidance.
5. Add model-output validation while keeping diagnosis blocked.
