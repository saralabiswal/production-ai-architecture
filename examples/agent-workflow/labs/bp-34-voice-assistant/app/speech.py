"""Speech boundaries used by the voice assistant."""
# Author: Sarala Biswal
# LinkedIn: https://www.linkedin.com/in/saralabiswal
# GitHub: https://github.com/saralabiswal


from __future__ import annotations

from .schemas import Transcript, VoiceTurnRequest


class AutomaticSpeechRecognizer:
    """Convert audio into text.

    The lab uses `audio_text` as already-transcribed speech. In production this
    boundary would call an Automatic Speech Recognition provider or an internal
    streaming speech-to-text service.
    """

    def transcribe(self, request: VoiceTurnRequest) -> Transcript:
        """Sequence 02: produce transcript text and confidence."""

        text = request.audio_text.strip()
        confidence = 0.95 if text else 0.0
        return Transcript(text=text, confidence=confidence, locale=request.locale)


class TextToSpeechSynthesizer:
    """Convert response text into playable audio."""

    def synthesize(self, session_id: str, text: str) -> str:
        """Sequence 07: return a deterministic audio reference."""

        # This URI is not a real audio file. It lets tests prove that synthesis
        # would happen after response generation without requiring audio assets.
        normalized = text.lower().replace(" ", "-")[:48]
        return f"tts://{session_id}/{normalized}"
