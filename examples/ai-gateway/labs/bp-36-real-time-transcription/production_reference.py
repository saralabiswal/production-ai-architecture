"""Production reference sketch for real-time transcription."""
# Author: Sarala Biswal
# LinkedIn: https://www.linkedin.com/in/saralabiswal
# GitHub: https://github.com/saralabiswal


from __future__ import annotations

from typing import Protocol


class StreamAdmissionService(Protocol):
    def admit(self, tenant_id: str, stream_id: str) -> dict:
        """Return admission decision based on tenant and global stream capacity."""


class AudioStreamBuffer(Protocol):
    def append(self, stream_id: str, chunk: bytes, metadata: dict) -> dict:
        """Store ordered audio chunk metadata and return stream state."""


class StreamingSpeechToTextProvider(Protocol):
    def send_chunk(self, stream_id: str, chunk: bytes) -> dict:
        """Return partial, stabilized, or final transcript event."""


class TranscriptionPolicyEngine(Protocol):
    def evaluate_event(self, event: dict, stream_context: dict) -> dict:
        """Return retention, redaction, degradation, and routing decisions."""


class TranscriptAuditSink(Protocol):
    def write(self, event: dict) -> None:
        """Persist stream admission, chunk, provider, transcript, and policy evidence."""


# Production path:
# 1. Admit stream by tenant quota, global capacity, language, and region.
# 2. Receive ordered audio chunks over a streaming protocol.
# 3. Forward chunks to a streaming speech-to-text provider.
# 4. Emit partial, stabilized, and final transcript events.
# 5. Apply retention, redaction, and residency policy.
# 6. Audit admission, chunk sequence, latency, provider, transcript status, and reasons.
