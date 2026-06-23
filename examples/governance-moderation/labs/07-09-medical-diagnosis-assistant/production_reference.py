"""Production reference sketch for a medical diagnosis assistant.

This file is intentionally not wired into the lab tests. It shows the
production boundaries that replace the in-memory MVP pieces.

The architecture is framed as clinical decision support and triage, not
autonomous diagnosis.
"""
# Author: Sarala Biswal
# LinkedIn: https://www.linkedin.com/in/saralabiswal
# GitHub: https://github.com/saralabiswal


from __future__ import annotations

from dataclasses import dataclass
from typing import Protocol


@dataclass(frozen=True)
class ClinicalPolicyResult:
    """Output from a governed clinical policy engine."""

    allowed: bool
    review_required: bool
    emergency_required: bool
    reason_codes: list[str]
    policy_version: str


@dataclass(frozen=True)
class ClinicianReviewEvidence:
    """Limited evidence packet for clinician review."""

    request_id: str
    patient_id: str
    intake_summary: str
    signal_codes: list[str]
    guidance_source_ids: list[str]
    policy_version: str


class ConsentService(Protocol):
    """Production boundary for patient identity, consent, and delegated access."""

    def verify(self, patient_id: str, user_id: str, purpose: str) -> bool:
        """Return True only when clinical-assist consent is valid."""


class ClinicalGuidanceStore(Protocol):
    """Production boundary for approved, versioned medical guidance."""

    def retrieve(self, signal_codes: list[str]) -> list[dict]:
        """Return approved guidance snippets with source versions."""


class ClinicalPolicyEngine(Protocol):
    """Production boundary for triage, review, and prohibited-output policy."""

    def evaluate(self, intake: dict, signals: list[dict], guidance: list[dict]) -> ClinicalPolicyResult:
        """Return the next safe step without producing an autonomous diagnosis."""


class ClinicianReviewQueue(Protocol):
    """Production boundary for human clinical review."""

    def submit(self, evidence: ClinicianReviewEvidence) -> str:
        """Route structured evidence to the clinician workflow."""


class MedicalAuditSink(Protocol):
    """Production boundary for clinical audit evidence."""

    def write(self, event: dict) -> None:
        """Persist policy, signal, guidance, review, and trace evidence."""


# Example production control path:
#
# 1. Verify patient identity, consent, and delegated access.
# 2. Validate symptom intake shape and required fields.
# 3. Extract non-diagnostic signals and red flags.
# 4. Retrieve approved clinical guidance by signal code.
# 5. Run clinical policy for emergency referral or clinician review.
# 6. Validate that generated output contains no final diagnosis or treatment plan.
# 7. Create clinician review evidence for all diagnosis-related workflows.
# 8. Return triage status, next step, citations, and review packet ID.
# 9. Write audit with policy version, signal codes, guidance IDs, and trace ID.
