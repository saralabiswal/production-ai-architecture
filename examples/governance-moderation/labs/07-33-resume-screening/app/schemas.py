"""Typed contracts for the resume screening lab."""
# Author: Sarala Biswal
# LinkedIn: https://www.linkedin.com/in/saralabiswal
# GitHub: https://github.com/saralabiswal


from __future__ import annotations

from dataclasses import dataclass, field


@dataclass(frozen=True)
class JobCriteria:
    """Hiring criteria that can be explained and audited.

    Required skills are hard gates in this lab. Preferred skills and years of
    experience affect ranking, but they do not override a missing requirement.
    """

    role_id: str
    required_skills: list[str]
    preferred_skills: list[str]
    minimum_years_experience: int


@dataclass(frozen=True)
class ResumeProfile:
    """Normalized resume fields used by the screening system.

    `protected_attributes` is included to teach the control point. It is removed
    by the redaction step before scoring so age, gender, ethnicity, and similar
    attributes are not used as model inputs.
    """

    candidate_id: str
    skills: list[str]
    years_experience: int
    education: str
    work_summary: str
    protected_attributes: dict[str, str] = field(default_factory=dict)


@dataclass(frozen=True)
class ScreeningRequest:
    """Sequence 01: one candidate screening request."""

    request_id: str
    tenant_id: str
    job: JobCriteria
    resume: ResumeProfile
    idempotency_key: str


@dataclass(frozen=True)
class ScreeningScore:
    """Explainable score produced from redacted resume features."""

    score: int
    matched_required: list[str]
    matched_preferred: list[str]
    missing_required: list[str]
    reason_codes: list[str]


@dataclass(frozen=True)
class ScreeningDecision:
    """Final outcome returned to the recruiting workflow."""

    request_id: str
    candidate_id: str
    status: str
    score: int
    reason_codes: list[str]
    review_id: str | None = None
    audit_event_id: str | None = None
    replayed: bool = False


@dataclass(frozen=True)
class ReviewPacket:
    """Human-review packet for borderline or policy-sensitive candidates."""

    review_id: str
    candidate_id: str
    role_id: str
    score: int
    reason_codes: list[str]


@dataclass(frozen=True)
class AuditEvent:
    """Immutable evidence for one screening decision."""

    event_id: str
    request_id: str
    candidate_id: str
    status: str
    score: int
    reason_codes: list[str]
