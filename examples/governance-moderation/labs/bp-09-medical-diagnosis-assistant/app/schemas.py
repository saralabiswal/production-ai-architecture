"""Typed contracts for the Medical Diagnosis Assistant lab.

This lab is intentionally framed as clinical decision support and triage. It
does not produce autonomous diagnoses or treatment plans.

Comment format:
- Sequence XX: maps code to `docs/diagrams/medical-diagnosis-assistant/code-calling-sequence.md`.
- Gate N: marks a safety or governance control point.
- Purpose: explains why the object exists in the architecture.
"""
# Author: Sarala Biswal
# LinkedIn: https://www.linkedin.com/in/saralabiswal
# GitHub: https://github.com/saralabiswal


from __future__ import annotations

from dataclasses import dataclass, field


@dataclass(frozen=True)
class PatientContext:
    """Sequence 01: patient and consent context for one intake request."""

    patient_id: str
    tenant_id: str
    age: int
    known_conditions: list[str] = field(default_factory=list)
    medications: list[str] = field(default_factory=list)
    consent_flags: list[str] = field(default_factory=list)


@dataclass(frozen=True)
class MedicalIntakeRequest:
    """Sequence 02: symptom intake request.

    Purpose: production systems need structured context before any model or
    triage logic runs. This keeps symptoms, vitals, severity, consent, and
    idempotency visible.
    """

    request_id: str
    patient: PatientContext
    symptoms: str
    duration_days: int
    severity_0_to_10: int
    idempotency_key: str
    vitals: dict[str, str] = field(default_factory=dict)


@dataclass(frozen=True)
class ClinicalSignal:
    """Non-diagnostic clinical signal extracted from the intake."""

    category: str
    severity: str
    reason_codes: list[str]


@dataclass(frozen=True)
class GuidanceSource:
    """Approved clinical guidance reference used for triage explanation."""

    source_id: str
    title: str
    text: str


@dataclass(frozen=True)
class TriageDecision:
    """Policy decision for the next safe step."""

    status: str
    reason_codes: list[str]
    policy_version: str = "medical-triage-policy-v1"


@dataclass(frozen=True)
class ReviewPacket:
    """Limited evidence packet for clinician review."""

    packet_id: str
    request_id: str
    patient_id: str
    signals: list[ClinicalSignal]
    decision: TriageDecision
    guidance_source_ids: list[str]


@dataclass(frozen=True)
class MedicalAssistantResponse:
    """Stable response for denied, review, emergency, and replayed outcomes."""

    request_id: str
    status: str
    patient_summary: str
    next_step: str
    signals: list[ClinicalSignal]
    citations: list[GuidanceSource]
    reason_codes: list[str]
    review_packet_id: str | None = None
    audit_event_id: str | None = None
    replayed: bool = False


@dataclass(frozen=True)
class AuditEvent:
    """Sequence 12: terminal evidence for one medical-assistant request."""

    event_id: str
    request_id: str
    patient_id: str
    status: str
    reason_codes: list[str]
    guidance_source_ids: list[str]
