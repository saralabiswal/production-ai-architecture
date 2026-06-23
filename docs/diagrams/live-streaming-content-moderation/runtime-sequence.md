# Live Streaming Content Moderation Runtime Sequence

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
  participant I as Stream Ingest
  participant S as Moderation Service
  participant C as Classifier
  participant P as Policy
  participant R as Review
  participant K as Strikes
  participant A as Audit

  I->>S: Submit stream segment
  S->>S: Check idempotency key
  alt Duplicate segment
    S-->>I: Return saved action with replayed=true
  else New segment
    S->>C: Classify text and frame labels
    C-->>S: Moderation signals
    S->>K: Load creator strikes
    S->>P: Decide real-time action
    alt Intervention action
      S->>R: Create review packet
      S->>K: Add creator strike
    else Continue or warn
      S->>S: No review required
    end
    S->>A: Write moderation audit
    S-->>I: Moderation result
  end
```

## Design Notes

- Segment idempotency prevents duplicate strikes.
- Review is created for intervention actions.
- Creator strikes make repeated risk escalate to stream termination.
