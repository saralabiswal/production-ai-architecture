"""Production reference sketch for an AI voice assistant."""
# Author: Sarala Biswal
# LinkedIn: https://www.linkedin.com/in/saralabiswal
# GitHub: https://github.com/saralabiswal


from __future__ import annotations

from typing import Protocol


class StreamingSpeechRecognizer(Protocol):
    def transcribe_stream(self, audio_stream: object, locale: str) -> dict:
        """Return partial and final Automatic Speech Recognition transcript events."""


class IntentModel(Protocol):
    def classify(self, transcript: str, session_context: dict) -> dict:
        """Return typed intent, slots, confidence, and model version."""


class ToolOrchestrator(Protocol):
    def execute(self, intent: dict, user_context: dict) -> dict:
        """Execute an authorized tool and return structured result evidence."""


class SpeechSynthesizer(Protocol):
    def synthesize(self, text: str, voice_config: dict) -> object:
        """Return Text-to-Speech audio bytes or a streaming audio response."""


class VoiceAuditSink(Protocol):
    def write(self, event: dict) -> None:
        """Persist turn, transcript, intent, tool, handoff, and latency evidence."""


# Production path:
# 1. Stream user audio into Automatic Speech Recognition.
# 2. Classify intent from final transcript and session context.
# 3. Apply safety, authorization, and confirmation policy.
# 4. Execute bounded tools or route to human handoff.
# 5. Generate response text and synthesize speech.
# 6. Audit transcript confidence, intent, tool, response, latency, and reasons.
