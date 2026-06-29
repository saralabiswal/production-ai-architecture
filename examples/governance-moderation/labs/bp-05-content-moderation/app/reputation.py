"""User strike accounting for AI Content Moderation."""
# Author: Sarala Biswal
# LinkedIn: https://www.linkedin.com/in/saralabiswal
# GitHub: https://github.com/saralabiswal


from __future__ import annotations


class UserStrikeStore:
    """Track moderation strikes per user."""

    def __init__(self) -> None:
        self._strikes: dict[str, int] = {}

    def count(self, user_id: str) -> int:
        """Return current strike count."""

        return self._strikes.get(user_id, 0)

    def add(self, user_id: str) -> int:
        """Sequence 11: add one strike and return the new count."""

        self._strikes[user_id] = self.count(user_id) + 1
        return self._strikes[user_id]
