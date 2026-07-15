"""Text-to-speech adapter with a reliable native backend on Windows."""

from __future__ import annotations

import logging
import platform
import re
import subprocess
from pathlib import Path
from typing import Any


logger = logging.getLogger(__name__)
_engine: Any | None = None
_WINDOWS_TTS_SCRIPT = Path(__file__).with_name("windows_tts.ps1")


def clean_text(text: str) -> str:
    """Remove lightweight markdown and normalize whitespace before speaking."""

    text = re.sub(r"[#*`]", "", text)
    text = text.replace("-", " ")
    return re.sub(r"\s+", " ", text).strip()


def _split_for_speech(text: str, max_characters: int = 240) -> list[str]:
    """Keep every speech request short enough for a local engine queue."""

    sentences = re.split(r"(?<=[.!?])\s+", text)
    chunks: list[str] = []
    current_chunk = ""

    for sentence in sentences:
        if not sentence:
            continue
        candidate = f"{current_chunk} {sentence}".strip()
        if current_chunk and len(candidate) > max_characters:
            chunks.append(current_chunk)
            current_chunk = sentence
        else:
            current_chunk = candidate

    if current_chunk:
        chunks.append(current_chunk)
    return chunks


def _speak_with_windows_sapi(text: str) -> None:
    """Use Windows' native speech engine in a fresh process for each turn."""

    result = subprocess.run(
        [
            "powershell",
            "-NoProfile",
            "-ExecutionPolicy",
            "Bypass",
            "-File",
            str(_WINDOWS_TTS_SCRIPT),
            text,
        ],
        capture_output=True,
        text=True,
        timeout=120,
        check=False,
    )
    if result.returncode != 0:
        raise RuntimeError(result.stderr.strip() or "Windows text-to-speech failed.")


def _get_pyttsx3_engine() -> Any:
    """Create the portable fallback engine only on platforms that need it."""

    global _engine
    if _engine is None:
        import pyttsx3

        _engine = pyttsx3.init()
    return _engine


def _speak_with_pyttsx3(text: str) -> None:
    """Fallback for non-Windows platforms where System.Speech is unavailable."""

    engine = _get_pyttsx3_engine()
    engine.say(text)
    engine.runAndWait()


def speak(text: str) -> None:
    """Synchronously speak text before the client begins listening for an answer."""

    cleaned = clean_text(text)
    if not cleaned:
        return

    for chunk in _split_for_speech(cleaned):
        if platform.system() == "Windows":
            _speak_with_windows_sapi(chunk)
        else:
            _speak_with_pyttsx3(chunk)
