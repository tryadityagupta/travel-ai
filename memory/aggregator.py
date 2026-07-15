"""Group-level preference aggregation."""

from __future__ import annotations

from collections import Counter
from typing import Any


def aggregate_preferences(trip_data: dict[str, Any]) -> list[str]:
    """Rank interests by how many distinct participants selected them.

    Each participant's preferences are deduplicated before storage, so a person
    cannot increase a category's rank by repeating it in one answer.
    """

    interests = [
        interest
        for user in trip_data.get("users", {}).values()
        for interest in user.get("interests", [])
    ]

    return [interest for interest, _count in Counter(interests).most_common()]
