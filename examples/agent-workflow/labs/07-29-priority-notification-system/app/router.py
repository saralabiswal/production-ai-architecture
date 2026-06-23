"""Delivery routing for notification decisions."""
# Author: Sarala Biswal
# LinkedIn: https://www.linkedin.com/in/saralabiswal
# GitHub: https://github.com/saralabiswal


from __future__ import annotations

from .schemas import UserPreference


class NotificationRouter:
    """Choose delivery channel or digest."""

    def choose(self, score: int, preference: UserPreference) -> tuple[str, str | None, list[str]]:
        """Sequence 05: route high priority now, low priority to digest."""

        if score >= 70:
            if preference.quiet_hours:
                return "digest", None, ["quiet_hours_digest"]
            return "deliver", preference.channels[0], ["priority_delivery"]
        if score >= 30:
            return "digest", None, ["digest_delivery"]
        return "suppress", None, ["low_priority_suppressed"]
