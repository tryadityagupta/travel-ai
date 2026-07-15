"""Speech-to-text adapter backed by OpenAI transcription."""

from __future__ import annotations

from pathlib import Path

from openai import OpenAI

from config import settings


def _get_client() -> OpenAI:
    if not settings.openai_api_key:
        raise RuntimeError("OPENAI_API_KEY is not configured.")
    return OpenAI(api_key=settings.openai_api_key)


def transcribe(audio_file: str | Path) -> str:
    """Return English text transcribed from a WAV audio file."""

    with Path(audio_file).open("rb") as audio:
        transcript = _get_client().audio.transcriptions.create(
            model=settings.transcription_model,
            file=audio,
            language="en",
        )
    return transcript.text
