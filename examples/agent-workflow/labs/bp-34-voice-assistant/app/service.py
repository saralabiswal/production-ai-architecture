"""Main orchestration for the voice assistant."""
# Author: Sarala Biswal
# LinkedIn: https://www.linkedin.com/in/saralabiswal
# GitHub: https://github.com/saralabiswal


from __future__ import annotations

from dataclasses import replace

from .audit import AuditLog
from .intent import IntentRouter
from .policy import VoicePolicy
from .schemas import Intent, ToolResult, VoiceTurnRequest, VoiceTurnResponse
from .speech import AutomaticSpeechRecognizer, TextToSpeechSynthesizer
from .tools import VoiceToolRegistry


class VoiceAssistantService:
    """Handle one voice turn through speech, intent, tools, response, and audit."""

    def __init__(self, audit: AuditLog | None = None) -> None:
        self.speech_recognizer = AutomaticSpeechRecognizer()
        self.intent_router = IntentRouter()
        self.policy = VoicePolicy()
        self.tools = VoiceToolRegistry()
        self.synthesizer = TextToSpeechSynthesizer()
        self.audit = audit or AuditLog()
        self._idempotency_results: dict[str, VoiceTurnResponse] = {}

    def handle_turn(self, request: VoiceTurnRequest) -> VoiceTurnResponse:
        """Sequence 01-09: process one voice assistant turn."""

        # Gate 0: voice clients often retry because mobile networks are noisy.
        # Idempotency prevents duplicate reminder creation or duplicate audit
        # events when the same turn is submitted again.
        replayed = self._idempotency_results.get(request.idempotency_key)
        if replayed:
            return replace(replayed, replayed=True)

        transcript = self.speech_recognizer.transcribe(request)
        intent = self.intent_router.classify(transcript)
        policy_status, policy_reasons = self.policy.evaluate(transcript, intent)

        if policy_status == "tool_allowed":
            tool_result = self.tools.execute(intent)
            response_text = self._compose_tool_response(tool_result)
            status = "completed" if tool_result.success else "clarification_needed"
            reasons = [*policy_reasons, f"tool:{tool_result.tool_name}"]
        elif policy_status == "handoff_required":
            response_text = "I will connect you with a human support specialist."
            status = "handoff_required"
            reasons = policy_reasons
        else:
            response_text = "Can you rephrase that?"
            status = "clarification_needed"
            reasons = policy_reasons

        # Text-to-Speech runs after the response text is final. This avoids
        # synthesizing audio for a response that policy might later block.
        audio_uri = self.synthesizer.synthesize(request.session_id, response_text)
        return self._finish(request, intent, status, response_text, audio_uri, reasons)

    def _compose_tool_response(self, tool_result: ToolResult) -> str:
        """Turn a structured tool result into assistant text."""

        return tool_result.text

    def _finish(
        self,
        request: VoiceTurnRequest,
        intent: Intent,
        status: str,
        response_text: str,
        audio_uri: str,
        reason_codes: list[str],
    ) -> VoiceTurnResponse:
        """Write audit and save idempotency result in one place."""

        event = self.audit.write(request, status, intent.name, reason_codes)
        response = VoiceTurnResponse(
            request_id=request.request_id,
            session_id=request.session_id,
            status=status,
            transcript=request.audio_text.strip(),
            intent_name=intent.name,
            response_text=response_text,
            audio_uri=audio_uri,
            reason_codes=list(reason_codes),
            audit_event_id=event.event_id,
        )
        self._idempotency_results[request.idempotency_key] = response
        return response
