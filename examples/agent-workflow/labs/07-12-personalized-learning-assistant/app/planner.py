"""Adaptive learning plan builder."""
# Author: Sarala Biswal
# LinkedIn: https://www.linkedin.com/in/saralabiswal
# GitHub: https://github.com/saralabiswal


from __future__ import annotations

from .schemas import AssessmentResult, LearnerProfile, LearningPlan, LearningResource


class AdaptiveLearningPlanner:
    """Build a plan from assessment, profile, and content resources."""

    def plan(
        self,
        learner: LearnerProfile,
        assessment: AssessmentResult,
        resources: list[LearningResource],
    ) -> LearningPlan:
        """Sequence 07: choose the next activity and resource IDs."""

        if assessment.level == "review":
            activity = "reteach_with_hints"
            reason = "review_needed"
        elif learner.preferred_style == "quiz":
            activity = "short_quiz"
            reason = "preferred_quiz_style"
        else:
            activity = "guided_practice"
            reason = "practice_next"

        return LearningPlan(
            target_skill=assessment.target_skill,
            next_activity=activity,
            resource_ids=[resource.resource_id for resource in resources],
            reason_codes=[reason, *assessment.reason_codes],
        )
