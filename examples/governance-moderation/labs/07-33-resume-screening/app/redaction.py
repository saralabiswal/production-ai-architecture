"""Protected-attribute redaction before screening."""
# Author: Sarala Biswal
# LinkedIn: https://www.linkedin.com/in/saralabiswal
# GitHub: https://github.com/saralabiswal


from __future__ import annotations

from dataclasses import replace

from .schemas import ResumeProfile


class ResumeRedactor:
    """Remove attributes that must not influence screening scores."""

    def redact(self, resume: ResumeProfile) -> tuple[ResumeProfile, list[str]]:
        """Sequence 02: return a scoring-safe resume and redaction reasons."""

        reasons: list[str] = []

        # The important learning point is the boundary: redaction happens before
        # scoring. The scorer receives the same skills and experience, but it
        # cannot see protected attributes such as age, gender, or ethnicity.
        if resume.protected_attributes:
            reasons.append("protected_attributes_redacted")

        # `replace` creates a new immutable dataclass instance. The original
        # resume remains untouched for traceability, while the redacted copy is
        # the only object passed into scoring.
        return replace(resume, protected_attributes={}), reasons
