"""Generate the final group itinerary after preference collection is complete."""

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


def generate_itinerary(
    *,
    trip_details: dict[str, Any],
    group_interests: list[str],
    participants: list[dict[str, Any]],
) -> dict[str, list[str]]:
    """Ask the itinerary model for a balanced plan in a predictable JSON shape."""

    duration = (
        f"{trip_details['duration_value']} {trip_details['duration_unit']}"
    )
    response = _get_client().chat.completions.create(
        model=settings.itinerary_generation_model,
        response_format={"type": "json_object"},
        messages=[
            {
                "role": "system",
                "content": (
                    "You are an expert group travel planner. Create a realistic, "
                    "balanced itinerary. Honor the stated budget as a hard constraint. "
                    "Give every participant's clear interests representation where feasible; "
                    "frequency is a priority signal, not permission to ignore a minority. "
                    "Return only a JSON object whose keys are itinerary periods such as "
                    "day_1 or hour_1 and whose values are lists of short activity strings."
                ),
            },
            {
                "role": "user",
                "content": json.dumps(
                    {
                        "destination": trip_details["destination"],
                        "total_group_budget": trip_details["budget"],
                        "duration": duration,
                        "frequency_ranked_group_interests": group_interests,
                        "participant_preferences": participants,
                    }
                ),
            },
        ],
    )

    content = response.choices[0].message.content or "{}"
    try:
        payload = json.loads(content)
    except json.JSONDecodeError:
        logger.warning("Itinerary generator returned invalid JSON.")
        return {"error": ["The itinerary model returned an invalid response."]}

    if not isinstance(payload, dict):
        return {"error": ["The itinerary model did not return an itinerary object."]}

    itinerary: dict[str, list[str]] = {}
    for period, activities in payload.items():
        if not isinstance(period, str):
            continue
        if isinstance(activities, list):
            itinerary[period] = [str(activity) for activity in activities]
        elif isinstance(activities, str):
            itinerary[period] = [activities]

    return itinerary or {"error": ["The itinerary model returned no activities."]}
