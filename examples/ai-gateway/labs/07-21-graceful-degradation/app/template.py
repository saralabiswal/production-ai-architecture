"""Template fallback response composer."""
# Author: Sarala Biswal
# LinkedIn: https://www.linkedin.com/in/saralabiswal
# GitHub: https://github.com/saralabiswal


from __future__ import annotations

from .schemas import DegradationRequest


class TemplateResponder:
    """Produce a safe bounded response when the model is unavailable."""

    def compose(self, request: DegradationRequest) -> str:
        """Sequence 05: return useful structure without pretending the model ran."""

        return f"[template] I cannot generate a full answer right now. I can still route '{request.task}' for follow-up."
