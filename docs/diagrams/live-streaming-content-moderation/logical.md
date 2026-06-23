# Live Streaming Content Moderation Logical Architecture

## Author

| Field | Value |
| --- | --- |
| Name | Sarala Biswal |
| Role | Author / Maintainer |
| LinkedIn | https://www.linkedin.com/in/saralabiswal |
| GitHub | https://github.com/saralabiswal |

```mermaid
flowchart LR
  Segment[Stream Segment] --> Classifier[Text and Frame Classifier]
  Classifier --> Policy[Live Action Policy]
  Policy --> Action[Stream Action]
  Policy --> Review[Human Review]
  Policy --> Strikes[Creator Strikes]
  Review --> Audit[Audit]
  Strikes --> Audit
  Action --> Audit
  Audit --> Result[Moderation Result]
```

## Design Notes

- Classification can use transcript text, audio, image, and video signals.
- Policy chooses local or stream-level action.
- Repeat violations escalate through creator strikes.
- Audit evidence supports review and appeal.
