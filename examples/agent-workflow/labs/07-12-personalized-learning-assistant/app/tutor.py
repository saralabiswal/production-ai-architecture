"""Tutor response composer."""
# Author: Sarala Biswal
# LinkedIn: https://www.linkedin.com/in/saralabiswal
# GitHub: https://github.com/saralabiswal


from __future__ import annotations

from .schemas import LearningPlan, LearningRequest, LearningResource, TutorResponse


class TutorComposer:
    """Compose a grounded tutoring response from the selected plan."""

    def compose(
        self,
        request: LearningRequest,
        plan: LearningPlan,
        resources: list[LearningResource],
    ) -> TutorResponse:
        """Sequence 09: create teaching response, hints, and practice prompt."""

        resource = resources[0] if resources else None
        citation = [resource.resource_id] if resource else []
        grounding = resource.content if resource else "Let's work through the idea step by step."

        if plan.target_skill == "fractions":
            answer = f"{grounding} Start by checking whether the denominators match."
            hints = ["Find the denominator.", "Use equal-sized parts.", "Only add numerators after denominators match."]
            practice = "Try: 1/4 + 2/4. What stays the same?"
        elif plan.target_skill == "python_loops":
            answer = f"{grounding} Identify the sequence first, then decide what repeats."
            hints = ["Name the list.", "Write the repeated action.", "Check the loop variable."]
            practice = "Write a loop that prints each item in ['a', 'b', 'c']."
        else:
            answer = f"{grounding} Explain your current thinking, then we will refine it."
            hints = ["Restate the problem.", "Identify known facts.", "Try one small step."]
            practice = f"Create one example related to {request.topic}."

        return TutorResponse(answer=answer, hints=hints, practice_prompt=practice, citations=citation)
