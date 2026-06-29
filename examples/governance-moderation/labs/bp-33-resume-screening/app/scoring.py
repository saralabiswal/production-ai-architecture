"""Explainable resume scoring."""
# Author: Sarala Biswal
# LinkedIn: https://www.linkedin.com/in/saralabiswal
# GitHub: https://github.com/saralabiswal


from __future__ import annotations

from .schemas import JobCriteria, ResumeProfile, ScreeningScore


def _normalize(values: list[str]) -> set[str]:
    """Lowercase list values so matching is deterministic and case-insensitive."""

    return {value.strip().lower() for value in values if value.strip()}


class ResumeScorer:
    """Score a redacted resume against explicit job criteria."""

    def score(self, resume: ResumeProfile, job: JobCriteria) -> ScreeningScore:
        """Sequence 03: compute score and explain each major signal."""

        candidate_skills = _normalize(resume.skills)
        required = _normalize(job.required_skills)
        preferred = _normalize(job.preferred_skills)

        matched_required = sorted(required & candidate_skills)
        matched_preferred = sorted(preferred & candidate_skills)
        missing_required = sorted(required - candidate_skills)
        reasons: list[str] = []

        # Required skills are worth most of the score because they represent the
        # minimum bar for the role. A production system should keep these
        # criteria explicit and approved by recruiting and legal stakeholders.
        required_score = int((len(matched_required) / max(len(required), 1)) * 50)
        if missing_required:
            reasons.extend(f"missing_required_skill:{skill}" for skill in missing_required)
        else:
            reasons.append("required_skills_matched")

        # Preferred skills help rank candidates, but they are not hard gates.
        preferred_score = int((len(matched_preferred) / max(len(preferred), 1)) * 20)
        if matched_preferred:
            reasons.append("preferred_skills_matched")

        # Experience is capped at 20 points so extra years do not dominate the
        # decision and crowd out explicit skill criteria.
        experience_ratio = min(resume.years_experience / max(job.minimum_years_experience, 1), 1.0)
        experience_score = int(experience_ratio * 20)
        if resume.years_experience >= job.minimum_years_experience:
            reasons.append("experience_threshold_met")
        else:
            reasons.append("experience_below_threshold")

        # Education is intentionally light-weight in this lab. It contributes a
        # small signal but cannot rescue a missing required skill.
        education_score = 10 if resume.education.strip() else 0
        if education_score:
            reasons.append("education_present")

        score = min(100, required_score + preferred_score + experience_score + education_score)
        return ScreeningScore(
            score=score,
            matched_required=matched_required,
            matched_preferred=matched_preferred,
            missing_required=missing_required,
            reason_codes=reasons,
        )
