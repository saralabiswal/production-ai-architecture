# Voice Assistant Physical Architecture

## Author

| Field | Value |
| --- | --- |
| Name | Sarala Biswal |
| Role | Author / Maintainer |
| LinkedIn | https://www.linkedin.com/in/saralabiswal |
| GitHub | https://github.com/saralabiswal |

```mermaid
flowchart TB
  Device[Mobile or Smart Speaker] --> VoiceAPI[Voice Streaming API]
  VoiceAPI --> ASR[Automatic Speech Recognition Service]
  VoiceAPI --> Runtime[Assistant Runtime]
  Runtime --> Intent[Intent Model]
  Runtime --> Policy[Policy Service]
  Runtime --> Tools[Tool Gateway]
  Runtime --> Handoff[Human Handoff Queue]
  Runtime --> TTS[Text-to-Speech Service]
  Runtime --> Audit[(Turn Audit Store)]
  Ops[Metrics and Traces] --> Runtime
```

## Design Notes

- Streaming APIs handle partial audio and low-latency responses.
- The tool gateway centralizes authorization and side-effect controls.
- The audit store supports replay and incident review.
