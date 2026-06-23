# Live Streaming Content Moderation Physical Architecture

## Author

| Field | Value |
| --- | --- |
| Name | Sarala Biswal |
| Role | Author / Maintainer |
| LinkedIn | https://www.linkedin.com/in/saralabiswal |
| GitHub | https://github.com/saralabiswal |

```mermaid
flowchart TB
  Stream[Live Stream Ingest] --> Segmenter[Segmenter]
  Segmenter --> Classifiers[Text Audio Image Video Classifiers]
  Classifiers --> Policy[Moderation Policy Service]
  Policy --> ActionBus[Real-time Action Bus]
  ActionBus --> Playback[Playback and Chat Controls]
  Policy --> Review[Reviewer Console]
  Policy --> Reputation[(Creator Reputation Store)]
  Policy --> Audit[(Moderation Audit Store)]
  Ops[Metrics and Alerts] --> Policy
```

## Design Notes

- The action bus applies blur, mute, remove, or terminate decisions quickly.
- Reviewer console receives evidence packets.
- Reputation and audit stores preserve long-running creator and platform context.
