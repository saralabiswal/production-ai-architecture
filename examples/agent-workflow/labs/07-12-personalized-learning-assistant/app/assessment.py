"""Diagnostic assessment for learning requests."""
# Author: Sarala Biswal
# LinkedIn: https://www.linkedin.com/in/saralabiswal
# GitHub: https://github.com/saralabiswal


from __future__ import annotations

from .schemas import AssessmentResult, LearningRequest


class DiagnosticAssessor:
    """Infer target skill and learner level from profile plus question."""

    def assess(self, request: LearningRequest) -> AssessmentResult:
        """Sequence 05: produce a deterministic learning diagnosis.

        Purpose: production systems may call a model here. The lab returns a
        stable skill/level contract so personalization remains testable.
        """

        text = f"{request.topic} {request.question}".lower()
        if "fraction" in text or "denominator" in text:
            skill = "fractions"
        elif "python" in text or "loop" in text:
            skill = "python_loops"
        elif "main idea" in text or "passage" in text:
            skill = "reading_comprehension"
        else:
            skill = request.topic.lower().replace(" ", "_")

        if skill in request.learner.struggling_skills:
            return AssessmentResult(skill, "review", 0.9, ["known_struggle"])
        if skill in request.learner.mastered_skills:
            return AssessmentResult(skill, "practice", 0.82, ["mastered_skill_extension"])
        return AssessmentResult(skill, "practice", 0.74, ["new_skill"])
