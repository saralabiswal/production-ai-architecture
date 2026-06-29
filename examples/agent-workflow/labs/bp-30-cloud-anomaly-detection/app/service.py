"""Main orchestration for cloud anomaly detection."""
# Author: Sarala Biswal
# LinkedIn: https://www.linkedin.com/in/saralabiswal
# GitHub: https://github.com/saralabiswal


from __future__ import annotations

from dataclasses import replace

from .audit import AuditLog
from .baselines import BaselineRepository
from .correlation import IncidentCorrelator
from .detection import AnomalyDetector
from .policy import evaluate_request
from .schemas import AnomalyRequest, AnomalyResponse


class CloudAnomalyDetectionService:
    """Validate, detect, correlate, create incident, audit, and replay."""

    def __init__(self, baselines: BaselineRepository | None = None, audit: AuditLog | None = None) -> None:
        self.baselines = baselines or BaselineRepository()
        self.detector = AnomalyDetector(self.baselines)
        self.correlator = IncidentCorrelator()
        self.audit = audit or AuditLog()
        self._idempotency_results: dict[str, AnomalyResponse] = {}

    def analyze(self, request: AnomalyRequest) -> AnomalyResponse:
        """Sequence 01-06: run anomaly detection and incident correlation."""

        replayed = self._idempotency_results.get(request.idempotency_key)
        if replayed:
            return replace(replayed, replayed=True)

        policy_errors = evaluate_request(request)
        if policy_errors:
            return self._finish(request, "policy_denied", [], None, policy_errors)

        findings = self.detector.detect(request.metrics)
        if not findings:
            return self._finish(request, "normal", [], None, ["no_anomalies"])

        incident = self.correlator.correlate(findings)
        if incident:
            return self._finish(request, "incident_created", findings, incident, ["incident_created"])
        return self._finish(request, "anomaly_detected", findings, None, ["single_warning_anomaly"])

    def _finish(self, request: AnomalyRequest, status: str, findings, incident, reason_codes: list[str]) -> AnomalyResponse:
        """Write audit and save idempotency result in one place."""

        event = self.audit.write(request, status, reason_codes)
        response = AnomalyResponse(
            request_id=request.request_id,
            status=status,
            findings=list(findings),
            incident=incident,
            reason_codes=list(reason_codes),
            audit_event_id=event.event_id,
        )
        self._idempotency_results[request.idempotency_key] = response
        return response
