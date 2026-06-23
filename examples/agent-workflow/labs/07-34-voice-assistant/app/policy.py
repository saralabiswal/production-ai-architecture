"""Voice assistant safety and routing policy."""
# Author: Sarala Biswal
# LinkedIn: https://www.linkedin.com/in/saralabiswal
# GitHub: https://github.com/saralabiswal


from __future__ import annotations

from .schemas import Intent, Transcript


class VoicePolicy:
    """Decide whether a turn can use tools, needs clarification, or needs handoff."""

    def evaluate(self, transcript: Transcript, intent: Intent) -> tuple[str, list[str]]:
        """Sequence 04: return workflow status and policy reasons."""

        text = transcript.text.lower()

        # Emergency language should not be handled by a normal assistant tool.
        # The safest behavior is to route to an assisted handoff path.
        if any(marker in text for marker in ["emergency", "unsafe", "hurt myself"]):
            return "handoff_required", ["safety_handoff_required"]

        # Low-confidence or unknown intent asks for clarification instead of
        # guessing and executing the wrong tool.
        if intent.name == "unknown" or intent.confidence < 0.5:
            return "clarification_needed", ["intent_unclear"]

        if intent.name == "handoff":
            return "handoff_required", ["user_requested_handoff"]

        return "tool_allowed", ["voice_policy_passed"]
