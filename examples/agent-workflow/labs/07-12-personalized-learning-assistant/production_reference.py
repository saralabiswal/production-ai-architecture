"""Production reference sketch for a personalized learning assistant.

This file is intentionally not wired into the lab tests. It shows the
production boundaries that replace the in-memory MVP pieces.
"""
# Author: Sarala Biswal
# LinkedIn: https://www.linkedin.com/in/saralabiswal
# GitHub: https://github.com/saralabiswal


from __future__ import annotations

from dataclasses import dataclass
from typing import Protocol


@dataclass(frozen=True)
class MasterySnapshot:
    """Versioned learner mastery state."""

    learner_id: str
    skill_scores: dict[str, float]
    struggling_skills: list[str]
    mastered_skills: list[str]
    model_version: str


@dataclass(frozen=True)
class ContentRecommendation:
    """One governed learning resource recommendation."""

    resource_id: str
    skill: str
    difficulty: str
    reason_codes: list[str]


class ConsentService(Protocol):
    """Production boundary for learner, guardian, and tenant consent."""

    def verify(self, learner_id: str, purpose: str) -> bool:
        """Return True only when learning-assistant consent is valid."""


class MasteryModel(Protocol):
    """Production boundary for diagnostic assessment and mastery state."""

    def assess(self, learner_id: str, request: dict) -> MasterySnapshot:
        """Return current skill mastery and confidence."""


class ContentCatalog(Protocol):
    """Production boundary for curriculum-aligned learning content."""

    def recommend(self, mastery: MasterySnapshot, topic: str, limit: int) -> list[ContentRecommendation]:
        """Return approved content recommendations."""


class TutorModel(Protocol):
    """Production boundary for tutoring response generation."""

    def respond(self, request: dict, mastery: MasterySnapshot, resources: list[ContentRecommendation]) -> dict:
        """Return answer, hints, practice, citations, and safety metadata."""


class ProgressStore(Protocol):
    """Production boundary for learner progress events."""

    def write_event(self, event: dict) -> None:
        """Persist idempotent progress event."""


class LearningAuditSink(Protocol):
    """Production boundary for audit evidence."""

    def write(self, event: dict) -> None:
        """Persist policy, assessment, content, tutor, progress, and trace evidence."""


# Example production control path:
#
# 1. Verify learner identity, tenant, and consent.
# 2. Run academic-integrity and age-appropriateness policy.
# 3. Load mastery snapshot and recent progress.
# 4. Recommend approved content for the target skill.
# 5. Generate a tutor response with hints and practice, not answer dumping.
# 6. Validate response safety, citations, and curriculum alignment.
# 7. Write idempotent progress event.
# 8. Write audit with content, model, policy, and trace versions.
