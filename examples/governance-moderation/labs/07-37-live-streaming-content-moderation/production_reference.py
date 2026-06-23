"""Production reference sketch for live streaming content moderation."""
# Author: Sarala Biswal
# LinkedIn: https://www.linkedin.com/in/saralabiswal
# GitHub: https://github.com/saralabiswal


from __future__ import annotations

from typing import Protocol


class LiveSignalClassifier(Protocol):
    def classify_segment(self, segment: dict) -> list[dict]:
        """Return text, audio, image, and video safety signals with confidence."""


class LiveModerationPolicyEngine(Protocol):
    def decide(self, segment: dict, signals: list[dict], creator_context: dict) -> dict:
        """Return continue, warn, blur, mute, remove, terminate, or review action."""


class StreamActionPublisher(Protocol):
    def publish(self, stream_id: str, action: dict) -> None:
        """Send real-time action to playback, chat, creator, or operations systems."""


class LiveReviewWorkflow(Protocol):
    def create_packet(self, segment: dict, action: dict, evidence: dict) -> str:
        """Create reviewer packet with stream timeline evidence."""


class CreatorReputationStore(Protocol):
    def update(self, creator_id: str, action: dict) -> dict:
        """Update creator strike and trust state after moderation action."""


class LiveModerationAuditSink(Protocol):
    def write(self, event: dict) -> None:
        """Persist segment, signal, action, reviewer, appeal, and policy evidence."""


# Production path:
# 1. Receive live segment metadata, transcript spans, and frame evidence.
# 2. Classify text, audio, image, and video signals with confidence.
# 3. Apply channel, severity, creator-history, and jurisdiction policy.
# 4. Publish real-time playback or stream action.
# 5. Route risky interventions to reviewer workflow.
# 6. Update creator reputation and audit all evidence.
