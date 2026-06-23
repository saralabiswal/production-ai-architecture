"""Production reference sketch for Real-time AI Recommendation.

This file is intentionally not wired into the lab tests. It shows the production
boundaries that replace the in-memory MVP pieces.
"""
# Author: Sarala Biswal
# LinkedIn: https://www.linkedin.com/in/saralabiswal
# GitHub: https://github.com/saralabiswal


from __future__ import annotations

from dataclasses import dataclass
from typing import Protocol


@dataclass(frozen=True)
class OnlineFeatureVector:
    """Low-latency serving features resolved for one request."""

    user_features: dict[str, float]
    session_features: dict[str, float]
    context_features: dict[str, str]
    feature_version: str


class OnlineFeatureStore(Protocol):
    """Production boundary for online feature lookup."""

    def get_features(self, user_id: str, context: dict[str, str]) -> OnlineFeatureVector:
        """Return precomputed features within the serving budget."""


class CandidateService(Protocol):
    """Production boundary for candidate generation."""

    def candidates(self, user_id: str, surface: str, limit: int) -> list[dict]:
        """Return candidate item dictionaries from one or more sources."""


class Ranker(Protocol):
    """Production boundary for a model-backed ranker."""

    def rank(self, features: OnlineFeatureVector, candidates: list[dict], timeout_ms: int) -> list[dict]:
        """Return ranked candidates before post-ranking policy constraints."""


class RecommendationAuditSink(Protocol):
    """Production boundary for impression and serving audit."""

    def write(self, event: dict) -> None:
        """Persist recommendation serving metadata."""


# Example production control path:
#
# 1. Validate tenant, user, surface, and latency budget.
# 2. Read online features with a hard timeout.
# 3. Retrieve candidates from multiple candidate sources.
# 4. Apply hard policy filters before ranking.
# 5. Rank candidates with model version and feature version metadata.
# 6. Apply post-ranking constraints such as diversity and frequency caps.
# 7. Fall back to safe popular/editorial lists if serving budget is exceeded.
# 8. Write impression audit with request ID, items, ranker version, reason codes,
#    experiment bucket, and trace ID.
