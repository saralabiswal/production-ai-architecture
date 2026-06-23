# Logical View

## Author

| Field | Value |
| --- | --- |
| Name | Sarala Biswal |
| Role | Author / Maintainer |
| LinkedIn | https://www.linkedin.com/in/saralabiswal |
| GitHub | https://github.com/saralabiswal |

```mermaid
flowchart LR
  Intake[Patient Intake] --> Service[Medical Assistant Service]
  Service --> Idem[Idempotency Check]
  Idem --> Consent[Consent and Request Policy]
  Consent --> Signals[Non-diagnostic Signal Extraction]
  Signals --> Guidance[Approved Guidance Retrieval]
  Guidance --> Triage[Triage Policy]
  Triage --> Review[Clinician Review Packet]
  Triage --> Audit[Audit]
  Review --> Audit
  Audit --> Response[Stable Triage Response]
```
