# Voice Assistant Runtime Sequence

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
  participant D as Device
  participant S as Voice Assistant
  participant A as Speech Recognition
  participant I as Intent Router
  participant P as Policy
  participant T as Tools
  participant V as Text-to-Speech
  participant U as Audit

  D->>S: Submit voice turn
  S->>S: Check idempotency key
  alt Duplicate turn
    S-->>D: Return saved response with replayed=true
  else New turn
    S->>A: Transcribe audio
    A-->>S: Transcript
    S->>I: Classify intent
    I-->>S: Intent and slots
    S->>P: Evaluate safety and handoff policy
    alt Tool allowed
      S->>T: Execute bounded tool
      T-->>S: Tool result
    else Handoff or clarification
      S->>S: Compose safe response
    end
    S->>V: Synthesize response
    V-->>S: Audio URI
    S->>U: Write turn audit
    S-->>D: Voice response
  end
```

## Design Notes

- Idempotency protects side-effecting tools like reminders.
- Policy decides whether tool execution is allowed.
- Text-to-Speech runs after the final response text is known.
