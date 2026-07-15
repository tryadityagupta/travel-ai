"""Convert a participant's free-form statement into stable interest categories."""

from __future__ import annotations

import json
import logging
from typing import Any

from openai import OpenAI

from config import settings


logger = logging.getLogger(__name__)


def _get_client() -> OpenAI:
    if not settings.openai_api_key:
        raise RuntimeError("OPENAI_API_KEY is not configured.")
    return OpenAI(api_key=settings.openai_api_key)


def extract_preferences(statement: str) -> dict[str, list[str]]:
    """Extract normalized interests, returning an empty list on malformed output."""

    response = _get_client().chat.completions.create(
        model=settings.preference_extraction_model,
        response_format={"type": "json_object"},
        messages=[
            {
                "role": "system",
                "content": (
                    "Extract travel interests from one participant statement. "
                    "Return JSON only with exactly one key: interests. "
                    "The value must be a list of concise lowercase travel categories. "
                    "Map specific requests to useful categories, for example temples "
                    "to culture, beaches to beach, and seafood to food. "
                    "If no preference is clear, return an empty list."
                ),
            },
            {"role": "user", "content": statement},
        ],
    )

    content = response.choices[0].message.content or "{}"
    try:
        payload: Any = json.loads(content)
    except json.JSONDecodeError:
        logger.warning("Preference extractor returned invalid JSON.")
        return {"interests": []}

    raw_interests = payload.get("interests", []) if isinstance(payload, dict) else []
    if not isinstance(raw_interests, list):
        return {"interests": []}

    interests = [
        interest.strip().lower()
        for interest in raw_interests
        if isinstance(interest, str) and interest.strip()
    ]
    return {"interests": list(dict.fromkeys(interests))}
