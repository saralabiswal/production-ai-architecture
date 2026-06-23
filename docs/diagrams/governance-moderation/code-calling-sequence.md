# Governance Moderation Code Calling Sequence

## Author

| Field | Value |
| --- | --- |
| Name | Sarala Biswal |
| Role | Author / Maintainer |
| LinkedIn | https://www.linkedin.com/in/saralabiswal |
| GitHub | https://github.com/saralabiswal |

This view maps the Governance Moderation architecture to `examples/governance-moderation/app/`.

```mermaid
sequenceDiagram
  autonumber
  participant Test as test_governance_moderation.py
  participant Req as ModerationRequest
  participant S as GovernanceModerationService
  participant C as SafetyClassifier
  participant P as ModerationPolicy
  participant Q as ReviewQueue
  participant A as AuditLog

  Test->>Req: 01. ModerationRequest(...)
  Test->>S: 02. moderate(request)
  S->>C: 03. classify(request.content)
  C-->>S: 04. Classification
  S->>P: 05. decide(classification)
  P-->>S: 06. PolicyDecision
  alt Review, block, or escalate
    S->>S: 07a. _evidence(request, classification, decision)
  end
  alt Review or escalate
    S->>Q: 08b. add(evidence, status)
    Q-->>S: 09b. ReviewItem
  end
  S->>A: 10. write(request, decision)
  A-->>S: 11. AuditEvent
  S-->>Test: 12. ModerationResult

  opt Appeal path
    Test->>S: 13. appeal(request, reason)
    S->>Q: 14. add(appeal evidence, appeal_pending)
    Q-->>S: 15. ReviewItem
    S->>A: 16. write(request, appeal_decision)
    A-->>S: 17. AuditEvent
    S-->>Test: 18. AppealResult
  end
```

## Method Table

| Step | Method | Purpose | Input | Output |
| --- | --- | --- | --- | --- |
| 01 | `ModerationRequest(...)` | Build the typed moderation request. | Content ID, user, content, channel. | `ModerationRequest`. |
| 02 | `GovernanceModerationService.moderate()` | Orchestrate classification, policy, evidence, review, and audit. | `ModerationRequest`. | `ModerationResult`. |
| 03 | `SafetyClassifier.classify()` | Assign category, severity, and matched terms. | Content text. | `Classification`. |
| 05 | `ModerationPolicy.decide()` | Convert classification into action and reason codes. | `Classification`. | `PolicyDecision`. |
| 07a | `_evidence()` | Build evidence packet without exposing raw content everywhere. | Request, classification, decision. | `EvidencePacket`. |
| 08b | `ReviewQueue.add()` | Queue review, escalation, or appeal work. | Evidence packet and status. | `ReviewItem`. |
| 10 | `AuditLog.write()` | Persist the governance decision with a content hash. | Request and decision. | `AuditEvent`. |
| 13 | `GovernanceModerationService.appeal()` | Create an appeal review item for a previous decision. | Original request and appeal reason. | `AppealResult`. |
