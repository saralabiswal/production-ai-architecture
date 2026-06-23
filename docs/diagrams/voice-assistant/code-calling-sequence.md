# Voice Assistant Code Calling Sequence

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
  participant Test as test_voice_assistant.py
  participant Req as VoiceTurnRequest
  participant Service as VoiceAssistantService
  participant ASR as AutomaticSpeechRecognizer
  participant Intent as IntentRouter
  participant Policy as VoicePolicy
  participant Tools as VoiceToolRegistry
  participant TTS as TextToSpeechSynthesizer
  participant Audit as AuditLog

  Test->>Req: 01. VoiceTurnRequest(...)
  Test->>Service: 02. handle_turn(request)
  Service->>Service: 03. check idempotency result
  Service->>ASR: 04. transcribe(request)
  ASR-->>Service: 05. Transcript
  Service->>Intent: 06. classify(transcript)
  Intent-->>Service: 07. Intent
  Service->>Policy: 08. evaluate(transcript, intent)
  opt tool_allowed
    Service->>Tools: 09. execute(intent)
  end
  Service->>TTS: 10. synthesize(session_id, response_text)
  Service->>Audit: 11. write(request, status, intent, reasons)
  Service-->>Test: 12. VoiceTurnResponse
```

## Method Table

| Step | Method | Purpose | Input | Output |
| --- | --- | --- | --- | --- |
| 01 | `VoiceTurnRequest(...)` | Build one voice turn. | Session, user, text stand-in for audio. | Request object. |
| 02 | `VoiceAssistantService.handle_turn()` | Orchestrate speech, intent, policy, tool, synthesis, and audit. | Voice turn request. | Voice response. |
| 04 | `AutomaticSpeechRecognizer.transcribe()` | Convert audio to transcript. | Request. | Transcript. |
| 06 | `IntentRouter.classify()` | Map transcript to typed intent. | Transcript. | Intent. |
| 08 | `VoicePolicy.evaluate()` | Decide tool, clarification, or handoff path. | Transcript and intent. | Status and reasons. |
| 09 | `VoiceToolRegistry.execute()` | Execute approved assistant tool. | Intent. | Tool result. |
| 10 | `TextToSpeechSynthesizer.synthesize()` | Convert response text into an audio reference. | Session and text. | Audio URI. |
| 11 | `AuditLog.write()` | Persist turn evidence. | Request, status, intent, reasons. | Audit event. |
