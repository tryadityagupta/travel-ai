"""Application orchestration for capturing preferences and planning a trip."""

from __future__ import annotations

import logging
from typing import Any

from llm.itinerary_generator import generate_itinerary
from llm.preference_extractor import extract_preferences
from memory.aggregator import aggregate_preferences
from memory.user_store import UserStore


logger = logging.getLogger(__name__)


def capture_preference(
    *,
    trip_id: str,
    user_id: str,
    speaker_name: str,
    statement: str,
    store: UserStore,
) -> dict[str, list[str]]:
    """Extract one speaker's interests and append them to the trip memory."""

    preferences = extract_preferences(statement)
    store.add_preference(
        trip_id=trip_id,
        user_id=user_id,
        display_name=speaker_name,
        interests=preferences["interests"],
    )
    logger.info("Captured preferences for user '%s' in trip '%s'.", user_id, trip_id)
    return preferences


def plan_trip(*, trip_id: str, store: UserStore) -> dict[str, Any]:
    """Aggregate completed group memory and generate the final itinerary.

    This function deliberately runs only after the voice client confirms every
    participant has spoken. Preference extraction happens earlier, once per turn.
    """

    trip_data = store.get_trip(trip_id)
    trip_details = trip_data["trip_details"]
    participants = [
        {
            "speaker_name": user["display_name"],
            "interests": user["interests"],
        }
        for user in trip_data["users"].values()
    ]
    group_interests = aggregate_preferences(trip_data)
    itinerary = generate_itinerary(
        trip_details=trip_details,
        group_interests=group_interests,
        participants=participants,
    )

    logger.info("Generated itinerary for trip '%s'.", trip_id)
    return {
        "trip_id": trip_id,
        "trip_details": trip_details,
        "participants": participants,
        "group_interests": group_interests,
        "itinerary": itinerary,
    }
