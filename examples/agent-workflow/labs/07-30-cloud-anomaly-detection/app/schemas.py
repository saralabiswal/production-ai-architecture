"""Typed contracts for the cloud anomaly detection lab."""
# Author: Sarala Biswal
# LinkedIn: https://www.linkedin.com/in/saralabiswal
# GitHub: https://github.com/saralabiswal


from __future__ import annotations

from dataclasses import dataclass


@dataclass(frozen=True)
class MetricPoint:
    """One metric value from cloud infrastructure."""

    service: str
    metric_name: str
    value: float


@dataclass(frozen=True)
class AnomalyRequest:
    """Sequence 01: one metric batch for anomaly detection."""

    request_id: str
    tenant_id: str
    region: str
    metrics: list[MetricPoint]
    idempotency_key: str


@dataclass(frozen=True)
class Baseline:
    """Expected metric range."""

    service: str
    metric_name: str
    expected: float
    tolerance_percent: float


@dataclass(frozen=True)
class AnomalyFinding:
    """One metric that deviates from baseline."""

    service: str
    metric_name: str
    value: float
    expected: float
    severity: str
    reason_code: str


@dataclass(frozen=True)
class Incident:
    """Incident created from correlated anomaly findings."""

    incident_id: str
    service: str
    severity: str
    runbook: str


@dataclass(frozen=True)
class AnomalyResponse:
    """Stable response for normal, anomalous, incident, denied, and replayed batches."""

    request_id: str
    status: str
    findings: list[AnomalyFinding]
    incident: Incident | None
    reason_codes: list[str]
    audit_event_id: str | None = None
    replayed: bool = False


@dataclass(frozen=True)
class AuditEvent:
    """Terminal evidence for anomaly decisions."""

    event_id: str
    request_id: str
    status: str
    reason_codes: list[str]
