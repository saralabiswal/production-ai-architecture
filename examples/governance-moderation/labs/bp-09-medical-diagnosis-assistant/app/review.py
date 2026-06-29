"""Clinician review queue for the Medical Diagnosis Assistant lab."""
# Author: Sarala Biswal
# LinkedIn: https://www.linkedin.com/in/saralabiswal
# GitHub: https://github.com/saralabiswal


from __future__ import annotations

from .schemas import ReviewPacket


class ClinicianReviewQueue:
    """Store review packets created by triage decisions."""

    def __init__(self) -> None:
        self.items: list[ReviewPacket] = []

    def add(self, packet: ReviewPacket) -> str:
        """Sequence 09: queue limited evidence for clinician review."""

        self.items.append(packet)
        return packet.packet_id
