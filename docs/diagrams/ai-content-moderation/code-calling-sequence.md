# AI Content Moderation Code Calling Sequence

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
  participant Test as test_ai_content_moderation.py
  participant Req as ContentModerationRequest
  participant S as ContentModerationService
  participant C as DeterministicContentClassifier
  participant P as ContentModerationPolicy
  participant R as ReviewQueue
  participant Q as QuarantineStore
  participant Strikes as UserStrikeStore
  participant A as AuditLog
  Test->>Req: 01. ContentModerationRequest(...)
  Test->>S: 02. moderate(request)
  S->>S: 03. check idempotency
  S->>C: 04. classify(content)
  S->>P: 05. decide(request, signals, prior_strikes)
  P-->>S: 06. ModerationDecision
  S->>S: 07. _evidence(...)
  alt review or escalation
    S->>R: 08a. add(evidence, status)
  end
  alt block or escalation
    S->>Q: 09b. add(content_id)
    S->>Strikes: 10b. add(user_id)
  end
  S->>A: 11. write(request, decision)
  S-->>Test: 12. ModerationResult
```

## Method Table

| Step | Method | Purpose | Input | Output |
| --- | --- | --- | --- | --- |
| `02` | `ContentModerationService.moderate()` | Orchestrates one moderation decision. | `ContentModerationRequest` | `ModerationResult` |
| `04` | `DeterministicContentClassifier.classify()` | Produces safety signals. | Content text | `list[ModerationSignal]` |
| `05` | `ContentModerationPolicy.decide()` | Converts signals, channel, and strikes into action. | Request, signals, strike count | `ModerationDecision` |
| `07` | `_evidence()` | Builds limited review evidence. | Request, signals, decision | `EvidencePacket` |
| `08a` | `ReviewQueue.add()` | Adds review or escalation work. | Evidence and status | `ReviewItem` |
| `09b` | `QuarantineStore.add()` | Hides blocked or escalated content. | Content ID | None |
| `10b` | `UserStrikeStore.add()` | Records block/escalation consequence. | User ID | Strike count |
| `11` | `AuditLog.write()` | Records terminal decision metadata. | Request and decision | `AuditEvent` |
