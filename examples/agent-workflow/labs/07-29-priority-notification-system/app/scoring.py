"""Priority scoring for notification events."""
# Author: Sarala Biswal
# LinkedIn: https://www.linkedin.com/in/saralabiswal
# GitHub: https://github.com/saralabiswal


from __future__ import annotations

from .schemas import NotificationEvent, UserPreference


class PriorityScorer:
    """Convert event severity and user signals into a priority score."""

    def score(self, event: NotificationEvent, preference: UserPreference) -> tuple[int, list[str]]:
        """Sequence 04: score the event instead of broadcasting blindly."""

        score = event.severity * 10
        reasons = [f"severity:{event.severity}"]
        text = f"{event.title} {event.body}".lower()
        matches = {keyword for keyword in preference.priority_keywords if keyword in text}
        if matches:
            score += 30
            reasons.extend(f"keyword:{keyword}" for keyword in sorted(matches))
        if event.event_type == "security":
            score += 20
            reasons.append("security_boost")
        return score, reasons
