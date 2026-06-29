# Live Streaming Content Moderation Lab

## Author

| Field | Value |
| --- | --- |
| Name | Sarala Biswal |
| Role | Author / Maintainer |
| LinkedIn | https://www.linkedin.com/in/saralabiswal |
| GitHub | https://github.com/saralabiswal |

Status: MVP

This lab implements a small live streaming content moderation workflow for blueprint `BP-37`.

It demonstrates text and frame signals, real-time action policy, creator strikes, review queues, audit, and idempotency.
It also includes optional AWS Rekognition and OCI Vision frame-moderation adapters for learning the production API boundary.

## What It Demonstrates

- transcript and frame-label classification
- safe stream continuation
- low-risk creator warnings
- medium-risk segment blur or mute
- high-risk segment removal
- critical or repeated-risk stream termination
- human-review packets
- audit events
- idempotent replay before duplicate reviews, strikes, or audit writes

## Module Map

```text
app/
  service.py       live segment moderation orchestration
  schemas.py       segment, signal, decision, review, result, and audit dataclasses
  classifier.py    deterministic text and frame classifier
  policy.py        real-time action ladder
  reputation.py    creator strike store
  review.py        human-review queue
  audit.py         terminal moderation evidence
  providers/
    aws_rekognition.py   AWS Rekognition frame moderation request shape
    oci_vision.py        OCI Vision frame analysis request shape
tests/
  test_live_streaming_content_moderation.py
  test_visual_moderation_providers.py
```

## Recommended Code Reading Path

1. `tests/test_live_streaming_content_moderation.py`: start with the moderation actions.
2. `app/schemas.py`: understand stream segment, signal, decision, review, and result objects.
3. `app/service.py`: read `LiveStreamingModerationService.moderate_segment()` from top to bottom.
4. `app/classifier.py`, `app/policy.py`, and `app/reputation.py`: follow signal detection through escalation.
5. `app/providers/aws_rekognition.py` and `app/providers/oci_vision.py`: see how real frame classifiers can feed the same signal contract.
6. `tests/test_visual_moderation_providers.py`: verify provider request shapes with fake clients.

## Run Tests

```bash
python3 -m unittest discover -s examples/governance-moderation/labs/bp-37-live-streaming-content-moderation/tests
```

Expected:

```text
Ran 9 tests
OK
```

## Cloud Provider References

- AWS path calls Rekognition `detect_moderation_labels()` for one sampled frame.
- OCI path calls Vision `analyze_image()` with inline frame bytes and image-analysis features.
- Both paths convert provider labels into the lab's `ModerationSignal` objects before policy runs.

## Related

- [Implementation Guide](IMPLEMENTATION_GUIDE.md)
- [Production Hardening](PRODUCTION_HARDENING.md)
- [Diagram Viewer](../../../../docs/diagrams/live-streaming-content-moderation/diagrams.html)
- [Blueprint BP-37](../../../../docs/blueprints/bp-37-live-streaming-content-moderation.md)
