# Voice Assistant Lab

## Author

| Field | Value |
| --- | --- |
| Name | Sarala Biswal |
| Role | Author / Maintainer |
| LinkedIn | https://www.linkedin.com/in/saralabiswal |
| GitHub | https://github.com/saralabiswal |

Status: MVP

This lab implements a small voice assistant workflow for blueprint `BP-34`.

It demonstrates Automatic Speech Recognition (speech-to-text), intent routing, policy checks, bounded tools, Text-to-Speech, audit, and idempotency.

## What It Demonstrates

- speech recognition boundary using text as a runnable stand-in
- deterministic intent routing
- safety and handoff policy
- bounded tool execution
- response synthesis into a deterministic audio URI
- audit events
- idempotent replay before duplicate side effects

## Module Map

```text
app/
  service.py       voice turn orchestration
  schemas.py       request, transcript, intent, tool, response, and audit dataclasses
  speech.py        Automatic Speech Recognition and Text-to-Speech boundaries
  intent.py        deterministic intent routing
  policy.py        safety, clarification, and handoff policy
  tools.py         bounded assistant tools
  audit.py         terminal turn evidence
tests/
  test_voice_assistant.py
```

## Run Tests

```bash
python3 -m unittest discover -s examples/agent-workflow/labs/bp-34-voice-assistant/tests
```

Expected:

```text
Ran 7 tests
OK
```

## Related

- [Implementation Guide](IMPLEMENTATION_GUIDE.md)
- [Production Hardening](PRODUCTION_HARDENING.md)
- [Diagram Viewer](../../../../docs/diagrams/voice-assistant/diagrams.html)
- [Blueprint BP-34](../../../../docs/blueprints/bp-34-voice-assistant.md)
