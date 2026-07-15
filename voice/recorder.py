"""Microphone recording adapter."""

from __future__ import annotations

import logging
from pathlib import Path

import sounddevice as sd
from scipy.io.wavfile import write

from config import settings


logger = logging.getLogger(__name__)


def record_audio(
    filename: str | Path = "input.wav",
    duration: int | None = None,
    samplerate: int = 16_000,
) -> str:
    """Record mono 16 kHz audio and return the WAV filename for transcription."""

    output_path = Path(filename)
    recording_duration = duration or settings.recording_duration_seconds
    print("\nSpeak now...")

    recording = sd.rec(
        int(recording_duration * samplerate),
        samplerate=samplerate,
        channels=1,
        dtype="int16",
    )
    sd.wait()
    write(output_path, samplerate, recording)

    logger.info("Audio recorded to %s.", output_path)
    return str(output_path)
