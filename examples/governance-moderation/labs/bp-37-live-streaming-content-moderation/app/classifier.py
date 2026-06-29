"""Deterministic text and frame classifier for live streams."""
# Author: Sarala Biswal
# LinkedIn: https://www.linkedin.com/in/saralabiswal
# GitHub: https://github.com/saralabiswal


from __future__ import annotations

from .schemas import ModerationSignal, StreamSegment


class LiveStreamClassifier:
    """Detect simple safety signals from transcript text and frame labels."""

    def classify(self, segment: StreamSegment) -> list[ModerationSignal]:
        """Sequence 02: return text and visual moderation signals."""

        signals: list[ModerationSignal] = []
        text = segment.text.lower()
        labels = {label.lower() for label in segment.frame_labels}

        # Text checks stand in for a text safety classifier over live captions or
        # chat. The categories are small so the policy path is easy to follow.
        if "self harm" in text or "hurt myself" in text:
            signals.append(ModerationSignal("self_harm", "critical", "transcript"))
        if "hate" in text:
            signals.append(ModerationSignal("hate", "high", "transcript"))
        if "violence" in text:
            signals.append(ModerationSignal("violence", "high", "transcript"))
        if "spam" in text:
            signals.append(ModerationSignal("spam", "low", "transcript"))

        # Frame labels stand in for a computer-vision moderation model. In a
        # production system, labels would include confidence and frame evidence.
        if "nudity" in labels:
            signals.append(ModerationSignal("nudity", "medium", "frame"))
        if "weapon" in labels:
            signals.append(ModerationSignal("weapon", "high", "frame"))

        return signals
