"""Notification deduplication."""
# Author: Sarala Biswal
# LinkedIn: https://www.linkedin.com/in/saralabiswal
# GitHub: https://github.com/saralabiswal


from __future__ import annotations

from .schemas import NotificationEvent


class DedupeStore:
    """Track delivered source IDs to prevent repeated notifications."""

    def __init__(self) -> None:
        self.seen: set[tuple[str, str]] = set()

    def duplicate(self, event: NotificationEvent) -> bool:
        """Sequence 03: return True when this source was already processed."""

        key = (event.user_id, event.source_id)
        if key in self.seen:
            return True
        self.seen.add(key)
        return False
