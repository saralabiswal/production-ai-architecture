"""Main orchestration for real-time transcription."""
# Author: Sarala Biswal
# LinkedIn: https://www.linkedin.com/in/saralabiswal
# GitHub: https://github.com/saralabiswal


from __future__ import annotations

from dataclasses import replace

from .admission import StreamAdmissionController
from .audit import AuditLog
from .buffer import StreamBufferStore
from .latency import TranscriptionLatencyPolicy
from .schemas import AudioChunk, StreamStartRequest, TranscriptEvent
from .transcriber import StreamingTranscriber


class RealTimeTranscriptionService:
    """Admit streams, process chunks, emit transcript events, audit, and replay."""

    def __init__(
        self,
        admission: StreamAdmissionController | None = None,
        audit: AuditLog | None = None,
    ) -> None:
        self.admission = admission or StreamAdmissionController()
        self.buffers = StreamBufferStore()
        self.latency = TranscriptionLatencyPolicy()
        self.transcriber = StreamingTranscriber()
        self.audit = audit or AuditLog()
        self._idempotency_results: dict[str, TranscriptEvent] = {}

    def start_stream(self, request: StreamStartRequest) -> TranscriptEvent:
        """Sequence 01-03: admit a stream and create stream state."""

        replayed = self._idempotency_results.get(request.idempotency_key)
        if replayed:
            return replace(replayed, replayed=True)

        admitted, reasons = self.admission.admit(request.stream_id)
        if not admitted:
            return self._finish(request.stream_id, "started", "rejected", "", 0, reasons, request.idempotency_key)

        self.buffers.create(request)
        return self._finish(request.stream_id, "started", "accepted", "", 0, reasons, request.idempotency_key)

    def ingest_chunk(self, chunk: AudioChunk) -> TranscriptEvent:
        """Sequence 04-08: process one ordered audio chunk."""

        replayed = self._idempotency_results.get(chunk.idempotency_key)
        if replayed:
            return replace(replayed, replayed=True)

        session = self.buffers.get(chunk.stream_id)
        if session is None or not session.active and not chunk.is_final:
            return self._finish(
                chunk.stream_id,
                "rejected",
                "rejected",
                "",
                chunk.sequence,
                ["unknown_or_closed_stream"],
                chunk.idempotency_key,
            )

        latency_reasons = self.latency.evaluate(session, chunk)
        appended, buffer_reasons = self.buffers.append(session, chunk)
        if not appended:
            return self._finish(
                chunk.stream_id,
                "rejected",
                "rejected",
                "",
                chunk.sequence,
                [*latency_reasons, *buffer_reasons],
                chunk.idempotency_key,
            )

        transcript = self.transcriber.transcribe(session, final=chunk.is_final)
        if chunk.is_final:
            self.admission.release(chunk.stream_id)
            return self._finish(
                chunk.stream_id,
                "final",
                "completed",
                transcript,
                chunk.sequence,
                [*latency_reasons, *buffer_reasons, "final_transcript"],
                chunk.idempotency_key,
            )

        status = "degraded" if session.degraded else "streaming"
        return self._finish(
            chunk.stream_id,
            "partial",
            status,
            transcript,
            chunk.sequence,
            [*latency_reasons, *buffer_reasons, "partial_transcript"],
            chunk.idempotency_key,
        )

    def _finish(
        self,
        stream_id: str,
        event_type: str,
        status: str,
        transcript: str,
        sequence: int,
        reason_codes: list[str],
        idempotency_key: str,
    ) -> TranscriptEvent:
        """Write audit and save idempotency result in one place."""

        event = self.audit.write(stream_id, event_type, status, reason_codes)
        response = TranscriptEvent(
            stream_id=stream_id,
            event_type=event_type,
            status=status,
            transcript=transcript,
            sequence=sequence,
            reason_codes=list(reason_codes),
            audit_event_id=event.event_id,
        )
        self._idempotency_results[idempotency_key] = response
        return response
