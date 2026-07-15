"""Central configuration loaded from environment variables."""

from dataclasses import dataclass
import os

from dotenv import load_dotenv


load_dotenv()


@dataclass(frozen=True)
class Settings:
    """Runtime settings with safe local-development defaults."""

    openai_api_key: str | None = os.getenv("OPENAI_API_KEY")
    preference_extraction_model: str = os.getenv(
        "PREFERENCE_EXTRACTION_MODEL", "gpt-4o-mini"
    )
    itinerary_generation_model: str = os.getenv(
        "ITINERARY_GENERATION_MODEL", "gpt-4o"
    )
    transcription_model: str = os.getenv(
        "TRANSCRIPTION_MODEL", "gpt-4o-mini-transcribe"
    )
    api_base_url: str = os.getenv("TRAVEL_AI_API_URL", "http://127.0.0.1:8000")
    recording_duration_seconds: int = int(os.getenv("RECORDING_DURATION_SECONDS", "7"))
    input_mode: str = os.getenv("TRAVEL_AI_INPUT_MODE", "voice").lower()


settings = Settings()
