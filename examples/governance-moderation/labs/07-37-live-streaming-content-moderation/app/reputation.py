"""Creator strike store for repeated live stream violations."""
# Author: Sarala Biswal
# LinkedIn: https://www.linkedin.com/in/saralabiswal
# GitHub: https://github.com/saralabiswal


from __future__ import annotations


class StreamStrikeStore:
    """Track creator-level strikes during moderation."""

    def __init__(self) -> None:
        self._strikes: dict[str, int] = {}

    def count(self, creator_id: str) -> int:
        """Return existing strikes for the creator."""

        return self._strikes.get(creator_id, 0)

    def add(self, creator_id: str) -> int:
        """Add one strike and return the new count."""

        self._strikes[creator_id] = self.count(creator_id) + 1
        return self._strikes[creator_id]
