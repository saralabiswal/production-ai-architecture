# Voice Assistant Logical Architecture

## Author

| Field | Value |
| --- | --- |
| Name | Sarala Biswal |
| Role | Author / Maintainer |
| LinkedIn | https://www.linkedin.com/in/saralabiswal |
| GitHub | https://github.com/saralabiswal |

```mermaid
flowchart LR
  Audio[Voice Turn] --> ASR[Automatic Speech Recognition]
  ASR --> Intent[Intent Router]
  Intent --> Policy[Safety and Handoff Policy]
  Policy --> Tools[Bounded Tools]
  Policy --> Handoff[Human Handoff]
  Tools --> Response[Response Composer]
  Handoff --> Response
  Response --> TTS[Text-to-Speech]
  TTS --> Audit[Audit]
  Audit --> Client[Voice Response]
```

## Design Notes

- Speech recognition and speech synthesis are provider boundaries.
- Policy runs before tool execution.
- Handoff is a normal path, not an exception.
- Audit captures transcript, intent, status, and reason codes.
