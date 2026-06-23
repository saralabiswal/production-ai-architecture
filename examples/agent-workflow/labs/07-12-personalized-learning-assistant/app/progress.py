"""Learner progress store."""
# Author: Sarala Biswal
# LinkedIn: https://www.linkedin.com/in/saralabiswal
# GitHub: https://github.com/saralabiswal


from __future__ import annotations

from .schemas import AssessmentResult, LearningPlan, ProgressUpdate


class ProgressStore:
    """Record learning progress after each completed assistant turn."""

    def __init__(self) -> None:
        self.events: list[ProgressUpdate] = []

    def update(self, learner_id: str, assessment: AssessmentResult, plan: LearningPlan) -> ProgressUpdate:
        """Sequence 11: write a simple progress event."""

        outcome = "review_assigned" if plan.next_activity == "reteach_with_hints" else "practice_assigned"
        event = ProgressUpdate(
            learner_id=learner_id,
            skill=assessment.target_skill,
            outcome=outcome,
            reason_codes=list(plan.reason_codes),
        )
        self.events.append(event)
        return event
