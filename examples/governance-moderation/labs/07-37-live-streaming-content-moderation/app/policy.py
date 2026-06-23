"""Policy action ladder for live stream moderation."""
# Author: Sarala Biswal
# LinkedIn: https://www.linkedin.com/in/saralabiswal
# GitHub: https://github.com/saralabiswal


from __future__ import annotations

from .schemas import ModerationDecision, ModerationSignal, StreamSegment

SEVERITY_RANK = {"low": 0, "medium": 1, "high": 2, "critical": 3}
STRICT_CHANNELS = {"kids", "ads"}


class LiveModerationPolicy:
    """Map stream signals and creator history to real-time actions."""

    def decide(
        self,
        segment: StreamSegment,
        signals: list[ModerationSignal],
        prior_strikes: int,
    ) -> ModerationDecision:
        """Sequence 03: choose continue, warn, blur, remove, or terminate."""

        if not signals:
            return ModerationDecision("continue_stream", ["safe_segment"])

        highest = max(signals, key=lambda signal: SEVERITY_RANK[signal.severity])

        # Critical safety events terminate the stream and route to review. Live
        # systems cannot wait for a batch decision when there is imminent harm.
        if highest.severity == "critical":
            return ModerationDecision("terminate_stream", [f"{highest.category}_critical"])

        # Repeat violations in a stream raise the action level. The third risky
        # segment becomes a stream termination instead of another local action.
        if prior_strikes >= 2 and highest.severity in {"medium", "high"}:
            return ModerationDecision("terminate_stream", [f"{highest.category}_repeat_violation"])

        if highest.severity == "high":
            return ModerationDecision("remove_segment", [f"{highest.category}_removed"])

        if highest.severity == "medium":
            if segment.channel in STRICT_CHANNELS:
                return ModerationDecision("remove_segment", [f"{highest.category}_strict_channel_removed"])
            action = "blur_segment" if highest.source == "frame" else "mute_segment"
            return ModerationDecision(action, [f"{highest.category}_{action}"])

        return ModerationDecision("warn_creator", [f"{highest.category}_warning"])
