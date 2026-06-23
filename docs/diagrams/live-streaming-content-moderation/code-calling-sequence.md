# Live Streaming Content Moderation Code Calling Sequence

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
  participant Test as test_live_streaming_content_moderation.py
  participant Segment as StreamSegment
  participant Service as LiveStreamingModerationService
  participant Classifier as LiveStreamClassifier
  participant Strikes as StreamStrikeStore
  participant Policy as LiveModerationPolicy
  participant Review as ReviewQueue
  participant Audit as AuditLog

  Test->>Segment: 01. StreamSegment(...)
  Test->>Service: 02. moderate_segment(segment)
  Service->>Service: 03. check idempotency result
  Service->>Classifier: 04. classify(segment)
  Classifier-->>Service: 05. ModerationSignal list
  Service->>Strikes: 06. count(creator_id)
  Service->>Policy: 07. decide(segment, signals, prior_strikes)
  opt intervention action
    Service->>Review: 08. enqueue(segment, reasons)
    Service->>Strikes: 09. add(creator_id)
  end
  Service->>Audit: 10. write(segment, action, reasons)
  Service-->>Test: 11. ModerationResult
```

## Method Table

| Step | Method | Purpose | Input | Output |
| --- | --- | --- | --- | --- |
| 01 | `StreamSegment(...)` | Build one live stream segment. | Transcript text and frame labels. | Segment object. |
| 02 | `LiveStreamingModerationService.moderate_segment()` | Orchestrate classification, policy, review, strikes, and audit. | Stream segment. | Moderation result. |
| 04 | `LiveStreamClassifier.classify()` | Detect text and frame signals. | Segment. | Signal list. |
| 06 | `StreamStrikeStore.count()` | Load creator history. | Creator ID. | Strike count. |
| 07 | `LiveModerationPolicy.decide()` | Choose real-time action. | Segment, signals, strikes. | Decision. |
| 08 | `ReviewQueue.enqueue()` | Create review packet for intervention. | Segment and reasons. | Review packet. |
| 09 | `StreamStrikeStore.add()` | Update creator strike count. | Creator ID. | New count. |
| 10 | `AuditLog.write()` | Persist moderation evidence. | Segment, action, reasons. | Audit event. |
