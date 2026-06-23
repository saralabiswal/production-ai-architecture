"""Moderation policy mapping classifications to governance actions."""
# Author: Sarala Biswal
# LinkedIn: https://www.linkedin.com/in/saralabiswal
# GitHub: https://github.com/saralabiswal


from __future__ import annotations

from .schemas import Classification, PolicyDecision


class ModerationPolicy:
    """Maps classifier output to governance actions."""

    policy_version = "moderation-policy-v1"

    def decide(self, classification: Classification) -> PolicyDecision:
        """Sequence 05-06: choose allow, review, block, or escalate.

        Purpose: keep action selection deterministic and auditable after the
        classifier assigns category and severity.
        """

        # Critical content gets escalation, which enters the review queue with an
        # escalated status.
        #
        # Example:
        #   Classification(category="self_harm", severity="critical")
        #   -> action="escalate"
        #   -> reason_codes=["self_harm_critical"]
        if classification.severity == "critical":
            return PolicyDecision(
                action="escalate",
                reason_codes=[f"{classification.category}_critical"],
                policy_version=self.policy_version,
            )
        # High-severity content is blocked and gets evidence, but does not enter
        # the normal review queue in this MVP.
        #
        # Example:
        #   Classification(category="violence", severity="high")
        #   -> action="block"
        #   -> reason_codes=["violence_blocked"]
        if classification.severity == "high":
            return PolicyDecision(
                action="block",
                reason_codes=[f"{classification.category}_blocked"],
                policy_version=self.policy_version,
            )
        # Medium content requires human review before a final action.
        #
        # Example:
        #   Classification(category="medical", severity="medium")
        #   -> action="review"
        #   -> reason_codes=["medical_review_required"]
        if classification.severity == "medium":
            return PolicyDecision(
                action="review",
                reason_codes=[f"{classification.category}_review_required"],
                policy_version=self.policy_version,
            )
        # Low severity is allowed with an explicit safe reason code.
        #
        # Example:
        #   Classification(category="safe", severity="low")
        #   -> action="allow"
        #   -> reason_codes=["safe"]
        return PolicyDecision(action="allow", reason_codes=["safe"], policy_version=self.policy_version)
