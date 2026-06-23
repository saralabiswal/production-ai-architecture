"""Correlation and incident creation."""
# Author: Sarala Biswal
# LinkedIn: https://www.linkedin.com/in/saralabiswal
# GitHub: https://github.com/saralabiswal


from __future__ import annotations

from collections import defaultdict

from .schemas import AnomalyFinding, Incident


class IncidentCorrelator:
    """Create incidents only when anomalies are strong or correlated."""

    def correlate(self, findings: list[AnomalyFinding]) -> Incident | None:
        """Sequence 04: group findings by service and decide if incident is needed."""

        by_service: dict[str, list[AnomalyFinding]] = defaultdict(list)
        for finding in findings:
            by_service[finding.service].append(finding)
        for service, service_findings in by_service.items():
            critical = any(finding.severity == "critical" for finding in service_findings)
            correlated = len(service_findings) >= 2
            if critical or correlated:
                severity = "critical" if critical else "warning"
                runbook = f"runbooks/{service}-incident.md"
                return Incident(f"inc_{service}_1", service, severity, runbook)
        return None
