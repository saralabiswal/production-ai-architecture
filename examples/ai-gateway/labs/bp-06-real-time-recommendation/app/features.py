"""Feature store for the Real-time AI Recommendation lab."""
# Author: Sarala Biswal
# LinkedIn: https://www.linkedin.com/in/saralabiswal
# GitHub: https://github.com/saralabiswal


from __future__ import annotations

from .schemas import UserFeatures


class InMemoryFeatureStore:
    """Small low-latency user feature store."""

    def __init__(self, users: dict[str, UserFeatures] | None = None) -> None:
        self.users = dict(users or {})

    def get(self, user_id: str) -> UserFeatures:
        """Sequence 04: return a user feature snapshot.

        Purpose: recommendation serving should not compute expensive history at
        request time. Production systems usually read precomputed online
        features from a low-latency feature store.
        """

        return self.users.get(user_id, UserFeatures(user_id=user_id, interests=set()))
