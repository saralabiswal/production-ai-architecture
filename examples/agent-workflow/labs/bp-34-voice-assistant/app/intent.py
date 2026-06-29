"""Intent detection for voice assistant turns."""
# Author: Sarala Biswal
# LinkedIn: https://www.linkedin.com/in/saralabiswal
# GitHub: https://github.com/saralabiswal


from __future__ import annotations

from .schemas import Intent, Transcript


class IntentRouter:
    """Map transcript text to a bounded set of supported intents."""

    def classify(self, transcript: Transcript) -> Intent:
        """Sequence 03: classify the user turn."""

        text = transcript.text.lower()

        # The lab uses deterministic keyword routing so readers can focus on the
        # architecture. A production assistant may use a language model here, but
        # it should still return a typed intent and confidence.
        if "weather" in text:
            city = "Seattle" if "seattle" in text else "current location"
            return Intent("get_weather", {"city": city}, 0.9)
        if "remind" in text or "reminder" in text:
            task = transcript.text.replace("remind me to", "").strip()
            return Intent("create_reminder", {"task": task or "follow up"}, 0.86)
        if "human" in text or "agent" in text:
            return Intent("handoff", {}, 0.9)
        return Intent("unknown", {}, 0.35)
