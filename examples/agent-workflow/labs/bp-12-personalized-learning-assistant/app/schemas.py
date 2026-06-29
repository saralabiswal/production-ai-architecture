"""Typed contracts for the Personalized Learning Assistant lab.

Comment format:
- Sequence XX: maps code to `docs/diagrams/personalized-learning-assistant/code-calling-sequence.md`.
- Gate N: marks a learning-safety or workflow control point.
- Purpose: explains why the object exists in the architecture.
"""
# Author: Sarala Biswal
# LinkedIn: https://www.linkedin.com/in/saralabiswal
# GitHub: https://github.com/saralabiswal


from __future__ import annotations

from dataclasses import dataclass, field


@dataclass(frozen=True)
class LearnerProfile:
    """Sequence 01: learner identity, skill state, and preferences."""

    learner_id: str
    tenant_id: str
    age_group: str
    goals: list[str]
    mastered_skills: list[str] = field(default_factory=list)
    struggling_skills: list[str] = field(default_factory=list)
    preferred_style: str = "guided"
    consent_flags: list[str] = field(default_factory=list)


@dataclass(frozen=True)
class LearningRequest:
    """Sequence 02: one tutoring request."""

    request_id: str
    learner: LearnerProfile
    topic: str
    question: str
    idempotency_key: str
    mode: str = "practice"


@dataclass(frozen=True)
class LearningResource:
    """One content item that can be recommended in a learning plan."""

    resource_id: str
    title: str
    skill: str
    difficulty: str
    content: str


@dataclass(frozen=True)
class AssessmentResult:
    """Diagnostic assessment of the current request."""

    target_skill: str
    level: str
    confidence: float
    reason_codes: list[str] = field(default_factory=list)


@dataclass(frozen=True)
class LearningPlan:
    """Adaptive plan returned before tutoring response composition."""

    target_skill: str
    next_activity: str
    resource_ids: list[str]
    reason_codes: list[str] = field(default_factory=list)


@dataclass(frozen=True)
class TutorResponse:
    """Tutor response that teaches without giving unsafe or inappropriate content."""

    answer: str
    hints: list[str]
    practice_prompt: str
    citations: list[str]


@dataclass(frozen=True)
class ProgressUpdate:
    """Progress event written after a completed learning turn."""

    learner_id: str
    skill: str
    outcome: str
    reason_codes: list[str]


@dataclass(frozen=True)
class LearningAssistantResult:
    """Stable response for completed, denied, review, and replayed runs."""

    request_id: str
    status: str
    assessment: AssessmentResult | None
    plan: LearningPlan | None
    tutor_response: TutorResponse | None
    progress_update: ProgressUpdate | None
    reason_codes: list[str] = field(default_factory=list)
    audit_event_id: str | None = None
    replayed: bool = False


@dataclass(frozen=True)
class AuditEvent:
    """Sequence 13: terminal learning-assistant evidence."""

    event_id: str
    request_id: str
    learner_id: str
    status: str
    topic: str
    reason_codes: list[str]
