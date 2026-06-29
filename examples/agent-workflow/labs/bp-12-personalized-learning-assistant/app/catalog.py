"""Learning content catalog for the Personalized Learning Assistant lab."""
# Author: Sarala Biswal
# LinkedIn: https://www.linkedin.com/in/saralabiswal
# GitHub: https://github.com/saralabiswal


from __future__ import annotations

from .schemas import LearningResource


class LearningCatalog:
    """Small in-memory catalog used for adaptive recommendations."""

    def __init__(self, resources: list[LearningResource] | None = None) -> None:
        self.resources = resources or default_resources()

    def recommend(self, skill: str, level: str, limit: int = 2) -> list[LearningResource]:
        """Sequence 06: choose resources for the diagnosed skill and level."""

        matches = [
            resource
            for resource in self.resources
            if resource.skill == skill and (resource.difficulty == level or level == "review")
        ]
        if not matches:
            matches = [resource for resource in self.resources if resource.skill == skill]
        return matches[:limit]


def default_resources() -> list[LearningResource]:
    return [
        LearningResource(
            "fractions_intro",
            "Fractions as Parts of a Whole",
            "fractions",
            "review",
            "Fractions represent equal parts of a whole.",
        ),
        LearningResource(
            "fractions_add",
            "Adding Fractions",
            "fractions",
            "practice",
            "Use common denominators before adding fractions.",
        ),
        LearningResource(
            "python_loops",
            "Python Loops",
            "python_loops",
            "practice",
            "A for loop repeats work for every item in a sequence.",
        ),
        LearningResource(
            "reading_main_idea",
            "Finding the Main Idea",
            "reading_comprehension",
            "review",
            "The main idea is what the passage is mostly about.",
        ),
    ]
