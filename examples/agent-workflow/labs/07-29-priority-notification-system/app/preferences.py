"""User preference repository."""
# Author: Sarala Biswal
# LinkedIn: https://www.linkedin.com/in/saralabiswal
# GitHub: https://github.com/saralabiswal


from __future__ import annotations

from .schemas import UserPreference


class PreferenceRepository:
    """Return notification preferences by user."""

    def __init__(self) -> None:
        self.preferences = {
            "user_1": UserPreference("user_1", ["push", "email"], False, priority_keywords={"incident", "payment"}),
            "quiet_user": UserPreference("quiet_user", ["push", "email"], True, priority_keywords={"incident"}),
            "muted_user": UserPreference("muted_user", ["email"], False, muted_event_types={"marketing"}),
        }

    def get(self, user_id: str) -> UserPreference:
        """Sequence 02: load user preferences before scoring."""

        return self.preferences.get(user_id, UserPreference(user_id, ["email"], False))
