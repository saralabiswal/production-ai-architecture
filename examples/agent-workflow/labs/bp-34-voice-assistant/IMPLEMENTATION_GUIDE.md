# Voice Assistant Implementation Guide

## Author

| Field | Value |
| --- | --- |
| Name | Sarala Biswal |
| Role | Author / Maintainer |
| LinkedIn | https://www.linkedin.com/in/saralabiswal |
| GitHub | https://github.com/saralabiswal |

Use this guide with [VoiceAssistantService.handle_turn()](app/service.py) and [test_voice_assistant.py](tests/test_voice_assistant.py).

## Mental Model

A voice assistant is a turn pipeline with policy around tools and handoff.

```text
Audio turn
  -> Automatic Speech Recognition
  -> intent routing
  -> policy
  -> tool execution or handoff
  -> response text
  -> Text-to-Speech
  -> audit
```

The lab uses text instead of real audio so the workflow can be tested locally.

## Main Gates

1. **Idempotency gate**: duplicate turn keys return the original response.
2. **Speech gate**: speech is converted to transcript and confidence.
3. **Intent gate**: transcript maps to a bounded intent.
4. **Policy gate**: unsafe, unclear, or handoff requests avoid normal tool execution.
5. **Tool gate**: only registered tools can execute.
6. **Synthesis gate**: final response text becomes an audio reference.
7. **Audit gate**: status, intent, and reason codes are recorded.

## File Roles

| File | Role |
| --- | --- |
| `service.py` | Main turn control flow |
| `speech.py` | Automatic Speech Recognition and Text-to-Speech boundaries |
| `intent.py` | Intent classification |
| `policy.py` | Safety, clarification, and handoff policy |
| `tools.py` | Tool registry |
| `audit.py` | Evidence record |
| `schemas.py` | Typed contracts |

## Walkthrough

Read the files in this order:

1. `schemas.py`: understand the request, transcript, intent, and response objects.
2. `speech.py`: see where real speech services would plug in.
3. `intent.py`: inspect deterministic routing.
4. `policy.py`: see why some turns ask clarification or hand off.
5. `tools.py`: inspect bounded tool execution.
6. `service.py`: follow the complete turn.
7. `tests/test_voice_assistant.py`: connect each branch to an executable case.

## Learning Exercises

1. Add streaming partial transcripts.
2. Add a calendar tool that requires confirmation.
3. Add per-locale routing and fallback.
4. Add barge-in handling for interrupted speech.
5. Add session memory for follow-up questions.
