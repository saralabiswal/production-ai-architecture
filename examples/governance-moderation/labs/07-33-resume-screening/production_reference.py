"""Production reference sketch for governed resume screening."""
# Author: Sarala Biswal
# LinkedIn: https://www.linkedin.com/in/saralabiswal
# GitHub: https://github.com/saralabiswal


from __future__ import annotations

from typing import Protocol


class ResumeParser(Protocol):
    def parse(self, resume_bytes: bytes) -> dict:
        """Return structured skills, experience, education, and evidence spans."""


class AttributeRedactionService(Protocol):
    def redact(self, candidate_profile: dict) -> dict:
        """Remove protected attributes and known proxies before scoring."""


class ScreeningModel(Protocol):
    def score(self, job_criteria: dict, candidate_profile: dict) -> dict:
        """Return score, matched evidence, model version, and reason codes."""


class ScreeningPolicyEngine(Protocol):
    def decide(self, job_criteria: dict, model_result: dict) -> dict:
        """Return shortlisted, rejected, or needs-review with policy reasons."""


class HiringReviewWorkflow(Protocol):
    def create_packet(self, application: dict, decision: dict) -> str:
        """Create recruiter-review packet for borderline or disputed applications."""


class HiringAuditSink(Protocol):
    def write(self, event: dict) -> None:
        """Persist criteria, score, decision, model version, and reviewer evidence."""


# Production path:
# 1. Parse the resume into structured job-relevant fields with source evidence.
# 2. Redact protected attributes and known proxies before scoring.
# 3. Score against explicit, versioned role criteria.
# 4. Apply policy thresholds and human-review requirements.
# 5. Route borderline or disputed applications to recruiter review.
# 6. Audit criteria version, model version, decision, reasons, and reviewer action.
