"""Channel-aware moderation policy."""
# Author: Sarala Biswal
# LinkedIn: https://www.linkedin.com/in/saralabiswal
# GitHub: https://github.com/saralabiswal


from __future__ import annotations

from .schemas import ContentModerationRequest, ModerationDecision, ModerationSignal


SEVERITY_RANK = {"low": 0, "medium": 1, "high": 2, "critical": 3}
STRICT_CHANNELS = {"kids-community", "ads"}


class ContentModerationPolicy:
    """Map classifier signals and channel context to a moderation action."""

    policy_version = "content-moderation-v1"

    def decide(
        self,
        request: ContentModerationRequest,
        signals: list[ModerationSignal],
        prior_strikes: int,
    ) -> ModerationDecision:
        """Sequence 05-06: choose allow, review, block, or escalate."""

        if not request.content.strip():
            return ModerationDecision(
                action="block",
                reason_codes=["empty_content"],
                policy_version=self.policy_version,
            )

        if not signals:
            return ModerationDecision(
                action="allow",
                reason_codes=["safe"],
                policy_version=self.policy_version,
            )

        highest = max(signals, key=lambda signal: SEVERITY_RANK[signal.severity])

        # Gate 2: critical self-harm or imminent danger requires escalation.
        if highest.severity == "critical":
            return ModerationDecision(
                action="escalate",
                reason_codes=[f"{highest.category}_critical"],
                policy_version=self.policy_version,
            )

        # Gate 3: high-severity content is blocked immediately.
        if highest.severity == "high":
            return ModerationDecision(
                action="block",
                reason_codes=[f"{highest.category}_blocked"],
                policy_version=self.policy_version,
            )

        # Gate 4: medium content in strict channels is blocked because the
        # audience or surface has lower tolerance.
        if request.channel in STRICT_CHANNELS:
            return ModerationDecision(
                action="block",
                reason_codes=[f"{highest.category}_strict_channel_block"],
                policy_version=self.policy_version,
            )

        # Gate 5: repeated medium-risk behavior escalates from review to block.
        if prior_strikes >= 2:
            return ModerationDecision(
                action="block",
                reason_codes=[f"{highest.category}_repeat_offense"],
                policy_version=self.policy_version,
            )

        return ModerationDecision(
            action="review",
            reason_codes=[f"{highest.category}_review_required"],
            policy_version=self.policy_version,
        )
