# Code Calling Sequence

## Author

| Field | Value |
| --- | --- |
| Name | Sarala Biswal |
| Role | Author / Maintainer |
| LinkedIn | https://www.linkedin.com/in/saralabiswal |
| GitHub | https://github.com/saralabiswal |

```mermaid
sequenceDiagram
  autonumber
  participant Test as test_medical_diagnosis_assistant.py
  participant Patient as PatientContext
  participant Request as MedicalIntakeRequest
  participant Service as MedicalDiagnosisAssistantService
  participant Intake as intake_policy.py
  participant Signals as ClinicalSignalExtractor
  participant Guidance as ApprovedGuidanceStore
  participant Triage as TriagePolicy
  participant Review as ClinicianReviewQueue
  participant Audit as AuditLog
  Test->>Patient: 01. PatientContext(...)
  Test->>Request: 02. MedicalIntakeRequest(...)
  Test->>Service: 03. assess(request)
  Service->>Intake: 04. evaluate_intake(request)
  Service->>Signals: 05. extract(request)
  Service->>Guidance: 06. retrieve(signals)
  Service->>Triage: 07. decide(request, signals)
  opt review route
    Service->>Review: 08. add(ReviewPacket)
  end
  Service->>Audit: 09. write(request, decision, guidance)
  Service-->>Test: 10. MedicalAssistantResponse
```
