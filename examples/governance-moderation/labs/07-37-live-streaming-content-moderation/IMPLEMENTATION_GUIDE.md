# Live Streaming Content Moderation Implementation Guide

## Author

| Field | Value |
| --- | --- |
| Name | Sarala Biswal |
| Role | Author / Maintainer |
| LinkedIn | https://www.linkedin.com/in/saralabiswal |
| GitHub | https://github.com/saralabiswal |

Use this guide with [LiveStreamingModerationService.moderate_segment()](app/service.py) and [test_live_streaming_content_moderation.py](tests/test_live_streaming_content_moderation.py).

## Mental Model

Live moderation is real-time policy over continuous segments.

```text
Stream segment
  -> text and frame classification
  -> action policy
  -> review if intervention needed
  -> strike update
  -> audit
```

The system must act quickly enough to protect viewers while preserving evidence for review and appeals.

## Main Gates

1. **Idempotency gate**: duplicate segment events return the original action.
2. **Classification gate**: transcript text and frame labels become safety signals.
3. **Policy gate**: severity and creator history choose the action.
4. **Review gate**: intervention actions create reviewer packets.
5. **Strike gate**: risky actions update creator strikes.
6. **Audit gate**: action, segment, and reason codes are recorded.

## File Roles

| File | Role |
| --- | --- |
| `service.py` | Main moderation control flow |
| `classifier.py` | Text and frame signal detection |
| `policy.py` | Real-time action ladder |
| `reputation.py` | Creator strike counts |
| `review.py` | Human-review packet |
| `audit.py` | Evidence record |
| `schemas.py` | Typed contracts |
| `providers/aws_rekognition.py` | Optional AWS Rekognition frame moderation adapter |
| `providers/oci_vision.py` | Optional OCI Vision frame analysis adapter |
| `tests/test_visual_moderation_providers.py` | Fake-client tests for visual moderation adapters |

## Walkthrough

Read the files in this order:

1. `schemas.py`: understand stream segment, signal, action, and result objects.
2. `classifier.py`: see how text and frame labels become signals.
3. `policy.py`: inspect the real-time action ladder.
4. `reputation.py`: see how repeat violations escalate.
5. `service.py`: follow the full segment path.
6. `tests/test_live_streaming_content_moderation.py`: connect each branch to an executable case.
7. `providers/aws_rekognition.py`: see how provider labels become `ModerationSignal` objects.
8. `providers/oci_vision.py`: compare the OCI image-analysis model tree.

## Cloud Provider Adapter Path

The lab's `classifier.py` is deterministic. Production systems usually add
provider classifiers for frames, video, audio, and transcript text, then send
normalized signals into the same policy engine.

1. `AwsRekognitionModerationAdapter.classify_frame()` calls AWS Rekognition `detect_moderation_labels()` for a sampled image frame.
2. `OciVisionModerationAdapter.classify_frame()` builds OCI Vision `AnalyzeImageDetails`, calls `analyze_image()`, and reads object/classification labels.
3. Both adapters convert provider labels into `ModerationSignal`, which keeps `policy.py` independent from AWS or OCI response formats.
4. `tests/test_visual_moderation_providers.py` verifies the request and normalization behavior without cloud credentials.

## Learning Exercises

1. Add appeal workflow for removed segments.
2. Add per-channel policy configuration.
3. Add confidence scores and evidence frame offsets.
4. Add stream-level quarantine for terminated streams.
5. Add reviewer resolution outcomes.
6. Add provider ensemble logic that requires multiple signals before high-impact actions.
